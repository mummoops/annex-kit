#!/usr/bin/env python3
"""Annex 훅: ① 막힘 알림(선택, 기본 꺼짐) ② 먼저 제안(대화를 시작할 때, 기본 켜짐).

Claude Code가 훅으로 부르면 "막힌 것 같은 신호"를 세고, 기준을 넘으면 Claude에게 한 줄을 넘긴다.
또 대화를 시작할 때 처음 한 번 "설정 시작"을, 2주마다 "모델 점검"을 한 줄로 제안하게 한다.
- 먼저 제안 끄기: 설정 폴더에 빈 파일 `annex-quiet`을 만든다.
- 먼저 제안이 만드는 것: 설정 폴더의 빈 표시 파일 `annex-hello`, `annex-model-check` 두 개뿐이다.
- 켜는 법: 설정 폴더(CLAUDE_CONFIG_DIR 또는 ~/.claude)에 `annex-stuck-hint` 파일이 있을 때만 일한다.
  (시험용: 환경변수 ANNEX_STUCK_HINT=1 이면 파일 없이도 켜진다.)
- 저장하는 것: 횟수와, 글을 잘게 쪼개 4자리로 줄인 조각 값뿐이다. 대화 글, 파일 내용, 오류 글은 저장하지 않는다.
  조각 값으로 원문을 쉽게 되살릴 수는 없지만, 특정 문구를 말했는지 짐작하는 것까지 막지는 못한다.
  그래서 파일은 나만 읽게(0600) 저장하고 임시 폴더에 3일만 둔다.
- 네트워크를 쓰지 않는다. 아무 파일도 고치지 않는다(임시 폴더의 횟수 파일만 쓴다).
- 어떤 오류가 나도 조용히 끝낸다(종료 코드 0). 작업을 막지 않는다.
"""
import hashlib
import json
import os
import re
import sys
import tempfile
import time

# ── 기준값(여기만 고치면 된다) ──────────────────────────
SAME_ERROR_LIMIT = 3       # 같은 도구에서 같은 오류가 이만큼 나오면 신호
SAME_FILE_LIMIT = 6        # 한 파일을 이만큼 고치면 신호
FRUSTRATED_LIMIT = 2       # 답답함이 보이는 말이 최근 6번 중 이만큼이면 신호
REPEAT_SIMILARITY = 0.8    # 직전 요청과 이만큼 비슷하면 "같은 요청 반복"
COOLDOWN_SECONDS = 600     # 한 번 알린 뒤 쉬는 시간
MAX_NUDGES_PER_SESSION = 3
LONG_PROMPT = 300          # 이보다 긴 글은 붙여 넣은 자료로 보고 건너뜀
KEEP_DAYS = 3              # 오래된 횟수 파일은 지운다

STRONG = ["막혔", "막혀", "모르겠", "어려워", "어렵다", "stuck", "i'm lost"]
SOFT = ["안 돼", "안돼", "안 되", "안되", "또 ", "또야", "왜 안", "왜 이래", "계속 안", "아직도",
        "여전히", "똑같", "이상해", "그게 아니라", "아니 그게", "다시 해", "still not",
        "doesn't work", "not working", "same error"]


def config_dir():
    return (os.environ.get("ANNEX_CONFIG_DIR") or os.environ.get("CLAUDE_CONFIG_DIR")
            or os.path.expanduser("~/.claude"))


def annex_home():
    return os.environ.get("ANNEX_HOME") or os.path.expanduser("~/Annex")


def state_dir():
    d = os.environ.get("ANNEX_SIGNALS_STATE_DIR") or os.path.join(
        tempfile.gettempdir(), "annex-signals-%s" % os.getuid())
    os.makedirs(d, mode=0o700, exist_ok=True)
    info = os.lstat(d)  # 링크이거나 남의 폴더면 쓰지 않는다
    if os.path.islink(d) or info.st_uid != os.getuid():
        raise RuntimeError("unsafe state dir")
    return d


def short_hash(text):
    return hashlib.sha1(text.encode("utf-8", "ignore")).hexdigest()[:10]


def bigrams(text):
    t = re.sub(r"[\s\W_]+", "", text.lower())
    # 글자 두 개씩 끊어 4자리 값으로 줄인다. 값이 서로 겹쳐서 원래 문장을 쉽게 되살릴 수 없고, 비슷한지만 잴 수 있다.
    return {short_hash(t[i:i + 2])[:4] for i in range(max(len(t) - 1, 0))}


def similarity(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / float(len(a | b))


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save(path, data):
    tmp = "%s.%d.tmp" % (path, os.getpid())
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(tmp, path)  # 한 번에 바꿔 끼워서 동시에 써도 깨지지 않는다


def clean_old(d):
    limit = time.time() - KEEP_DAYS * 86400
    for name in os.listdir(d):
        p = os.path.join(d, name)
        try:
            if os.path.isfile(p) and os.path.getmtime(p) < limit:
                os.remove(p)
        except OSError:
            pass


def message(reason):
    home = annex_home()
    lookups = ["① 이 프로젝트 두뇌의 wiki/concepts/추천-스킬.md"]
    index = os.path.join(home, "wiki", "concepts", "막힘-스킬-목록.md")
    if os.path.exists(index):
        lookups.append("② " + index)
    return (
        "[Annex 막힘 알림] 막힌 것 같아요: %s. "
        "지금 하던 시도를 그대로 되풀이하지 말고 방법을 바꾸세요. "
        "그다음 %s에서 지금 막힌 순간에 맞는 스킬이 있으면 **하나만** 한 줄로 제안하세요"
        "(이름, 왜 맞는지, 위험). 이미 거절한 스킬은 말하지 않고, 설치는 사용자가 정합니다. "
        "맞는 스킬이 없으면 스킬 이야기는 하지 말고 방법만 바꾸세요. "
        "사용자에게는 '막힘 알림이 켜져 있어서 알려 드려요'라고 한 줄만 덧붙이세요."
    ) % (reason, " 와 ".join(lookups))


MODEL_CHECK_DAYS = 14
SETUP_MARKS = ("프로젝트 시작 기본값", "Annex 먼저 제안")
HELLO_MSG = (
    "[Annex] 새로 설치됐고 설정을 아직 안 한 것 같아요. 사용자의 첫 요청을 먼저 처리한 뒤, 답 끝에 한 줄로 "
    "'설정 시작이라고 하면 모델 나눠 쓰기 같은 설정을 하나씩 물어보고 적용해 드려요. 처음이면 온보딩 시작도 있어요'"
    "라고 알리세요. 한 번만 말하고, 사용자가 거절하거나 무시하면 다시 말하지 않습니다. "
    "이 안내를 끄려면 설정 폴더에 annex-quiet 파일을 만들면 된다고 덧붙이세요.")
MODEL_MSG = (
    "[Annex] 모델과 Claude Code 버전을 확인할 시기예요(2주마다). 사용자의 첫 요청을 먼저 처리한 뒤, 한 줄로 "
    "'모델 점검해 줘라고 하면 새 모델과 새 버전이 있는지 확인해 드려요'라고만 알리세요. 한 번만 말합니다.")


def touch(path):
    with open(path, "a"):
        pass


def session_start():
    cfg = config_dir()
    if os.path.exists(os.path.join(cfg, "annex-quiet")):
        return None
    hello = os.path.join(cfg, "annex-hello")
    check = os.path.join(cfg, "annex-model-check")
    done = False
    try:
        with open(os.path.join(cfg, "CLAUDE.md"), encoding="utf-8") as f:
            text = f.read()
        done = any(m in text for m in SETUP_MARKS)
    except Exception:
        pass
    if not os.path.exists(hello):
        touch(hello)
        touch(check)
        return None if done else HELLO_MSG
    if done and (not os.path.exists(check)
                 or time.time() - os.path.getmtime(check) > MODEL_CHECK_DAYS * 86400):
        touch(check)
        os.utime(check, None)
        return MODEL_MSG
    return None


def check_prompt(ev, st):
    prompt = ev.get("prompt") or ""
    st["prompts"] = st.get("prompts", 0) + 1
    if len(prompt) > LONG_PROMPT or not prompt.strip():
        return None
    low = prompt.lower()
    # 같은 요청 반복
    grams = bigrams(prompt)
    last = st.get("last_grams", [])
    reason = None
    if len(grams) >= 6:
        for old in last:
            if similarity(grams, set(old)) >= REPEAT_SIMILARITY:
                reason = "같은 요청을 다시 하셨어요"
                break
    st["last_grams"] = (last + [sorted(grams)])[-3:]
    # 답답함이 보이는 말
    strong = any(k in low for k in STRONG)
    soft = any(k in low for k in SOFT)
    if strong or soft:
        st.setdefault("frus", []).append(st["prompts"])
    st["frus"] = [n for n in st.get("frus", []) if n > st["prompts"] - 6]
    if not reason:
        if strong:
            reason = "막혔다는 말씀이 있어요"
        elif len(st["frus"]) >= FRUSTRATED_LIMIT:
            reason = "답답함이 보이는 말이 이어지고 있어요"
    return reason


def check_failure(ev, st):
    err = (ev.get("error") or "").strip().splitlines()
    first = (err[-1] if err else "")[:120]
    key = str(ev.get("tool_name", "?"))[:60] + ":" + short_hash(re.sub(r"\d+", "#", first))
    fails = st.setdefault("fail", {})
    fails[key] = fails.get(key, 0) + 1
    if fails[key] >= SAME_ERROR_LIMIT:
        fails[key] = 0
        return "같은 오류가 %d번 나왔어요" % SAME_ERROR_LIMIT
    return None


def check_edit(ev, st):
    path = (ev.get("tool_input") or {}).get("file_path") or ""
    if not path:
        return None
    key = short_hash(path)
    files = st.setdefault("files", {})
    files[key] = files.get(key, 0) + 1
    if files[key] >= SAME_FILE_LIMIT:
        files[key] = 0
        return "같은 파일을 %d번 넘게 고쳤어요" % SAME_FILE_LIMIT
    return None


def main():
    try:
        ev = json.loads(sys.stdin.read(1000000), strict=False)
        name = ev.get("hook_event_name", "")
        if name == "SessionStart":
            msg = session_start()
            if msg:
                sys.stdout.write(json.dumps({"hookSpecificOutput": {
                    "hookEventName": "SessionStart", "additionalContext": msg}}, ensure_ascii=False))
                sys.stdout.flush()
            return
        if os.environ.get("ANNEX_STUCK_HINT") != "1" and not os.path.exists(
                os.path.join(config_dir(), "annex-stuck-hint")):
            return  # 막힘 알림은 꺼져 있음(기본)
        sid = re.sub(r"[^A-Za-z0-9_-]", "", ev.get("session_id", "") or "x")[:64]
        d = state_dir()
        path = os.path.join(d, sid + ".json")
        st = load(path)
        if name == "UserPromptSubmit":
            reason = check_prompt(ev, st)
        elif name == "PostToolUseFailure":
            reason = check_failure(ev, st)
        elif name == "PostToolUse":
            reason = check_edit(ev, st)
        else:
            reason = None
        out = None
        now = time.time()
        if (reason and st.get("nudges", 0) < MAX_NUDGES_PER_SESSION
                and now - st.get("last_nudge", 0) >= COOLDOWN_SECONDS):
            st["nudges"] = st.get("nudges", 0) + 1
            st["last_nudge"] = now
            out = {"hookSpecificOutput": {"hookEventName": name, "additionalContext": message(reason)}}
        save(path, st)
        if out:
            sys.stdout.write(json.dumps(out, ensure_ascii=False))
            sys.stdout.flush()
        try:
            clean_old(d)
        except Exception:
            pass
    except Exception:
        pass  # 어떤 경우에도 작업을 막지 않는다


if __name__ == "__main__":
    main()
    sys.exit(0)
