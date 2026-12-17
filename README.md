# Annex

**Claude Code가 프로젝트를 기억하고, 설정·인수인계·막힘 대응을 돕는 플러그인입니다.** macOS 기준입니다.

프로젝트의 결정과 실패를 파일에 남기고, 새 대화에서 이어 읽습니다. 매번 처음부터 설명하지 않아도 됩니다.

## 설치
[Claude Code를 설치](guide/README.md#2-설치)한 뒤 입력합니다.

```
/plugin marketplace add mummoops/annex-kit
/plugin install annex@annex
```

새 대화에서 **"설정 시작"**이라고 입력합니다.

## 스킬
| 스킬 | 부르는 말 | 하는 일 |
|---|---|---|
| [`setup`](guide/skills/setup/SKILL.md) | "설정 시작" | 모델 나눠 쓰기, 프로젝트 시작 규칙, GitHub·휴대폰·계정·막힘 알림을 한 가지씩 확인받고 적용합니다. "모델 점검해 줘"로 새 모델과 새 버전을 확인합니다. |
| [`project-brain`](guide/skills/project-brain/SKILL.md) | "프로젝트 시작" | 프로젝트별 위키(두뇌)를 만들고 자료를 정리·점검합니다. |
| [`handoff`](guide/skills/handoff/SKILL.md) | `/handoff` | 계정이나 컴퓨터를 바꿀 때 `HANDOFF.md`로 작업을 이어 줍니다. |
| [`unstick`](guide/skills/unstick/SKILL.md) | 막혔을 때 | 방법을 바꾸고, 맞는 스킬을 하나만 제안합니다. |
| [`onboarding`](guide/skills/onboarding/SKILL.md) | "온보딩 시작" | 처음 30분 실습입니다. |
| [`weekly-tools`](guide/skills/weekly-tools/SKILL.md) | "이번 주 정리해 줘" | GitHub 스킬 목록을 모아 정리하고, 모델·Claude Code 변경을 확인합니다. |

## 작동 방식
- **지식 분리:** 프로젝트 지식은 프로젝트별 브레인(`raw/` 원본, `wiki/` 정리본)에, 공통 교훈은 메인 브레인(`~/Annex`)에 둡니다.
- **작업 순서:** 읽기, 만들기, 확인, 적기, 비공개 저장소에 보관합니다.
- **모델 역할:** 본 작업 Sonnet, 조언 Opus, 보조 Haiku가 기본입니다. `sonnet`·`opus`·`haiku`는 별칭이라 새 모델이 나오면 따라가며, 고정할 수도 있습니다([근거](wiki/concepts/모델-설정.md)).

## 막혔을 때
같은 시도가 두 번 실패하거나 같은 요청을 다시 하면, 멈추고 방법을 바꾼 뒤 맞는 스킬을 **하나만** 제안합니다. 이 규칙은 프로젝트 `CLAUDE.md`에 적힙니다.

선택 기능인 **막힘 알림**은 컴퓨터가 대신 세어 알립니다. 같은 오류 3번, 같은 파일 6번 수정, 답답함이 보이는 말, 같은 요청 반복이 기준입니다. 기본은 꺼져 있고 "설정 시작"의 8번 항목에서 켭니다.
- 횟수와 잘게 쪼갠 조각 값만 나만 읽을 수 있는 임시 파일에 3일 둡니다. 네트워크를 쓰지 않고 작업을 막지 않습니다.
- 10분에 한 번, 한 대화에 세 번까지 알립니다. `python3`가 필요합니다.

## 원칙
- 설정은 물어본 뒤에만 바꾸고, 고치기 전에 원본을 `.bak`으로 복사합니다.
- 외부 스킬은 자동으로 설치하지 않습니다. 내용을 읽고 알린 뒤 사용자가 정합니다.
- 비밀번호, 키, 개인정보, 고객 자료는 올리지 않습니다.
- macOS에서 만들고 시험했습니다.

## 더 보기
- [설치 안내서](guide/README.md)
- [처음 30분 실습](guide/ONBOARDING.md)

## 라이선스
[MIT](LICENSE). 저작권 표시와 라이선스 문구를 남기면 자유롭게 쓰고 고치고 나눌 수 있습니다.
