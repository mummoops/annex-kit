# Claude Code 작업 안내서

Claude Code를 처음 사용하는 사람을 위한 안내서입니다.
전체 구조와 작동 방식은 [Annex 첫 화면](../README.md)에 있습니다.

## 학습 목표
이 안내서를 마치면 다음을 할 수 있습니다.
- Claude Code를 설치하고 로그인합니다.
- 프로젝트의 지식을 위키로 쌓습니다.
- 작업 결과를 GitHub 저장소에 보관합니다.

## 차례
1. 기본 개념
2. 설치
3. 기본 사용법
4. 확인과 자주 하는 실수
5. 심화 학습

## 1. 기본 개념
| 용어 | 뜻 |
|---|---|
| Claude Code | 컴퓨터의 파일을 읽고 고치며 명령을 실행하는 AI 도구입니다. |
| `CLAUDE.md` | 프로젝트 규칙을 적은 파일입니다. Claude가 작업을 시작할 때 읽습니다. |
| 브레인(위키) | 원본 자료(`raw/`)와 정리한 글(`wiki/`)을 모으는 폴더입니다. 프로젝트마다 하나씩 둡니다. |
| 스킬 | 자주 하는 일의 설명서입니다. `/이름`으로 실행합니다. |
| 저장소 | GitHub에서 프로젝트를 보관하는 공간입니다. |

## 2. 설치
macOS와 Windows는 대부분 같습니다. 다른 부분만 나눠 적었습니다.

### 준비물
- macOS 13 이상 또는 Windows 10(1809) 이상
- Claude 유료 요금제
- GitHub 계정
- git. Windows는 [Git for Windows](https://git-scm.com/download/win)를 설치합니다.

### 운영체제별 차이
| 구분 | macOS | Windows |
|---|---|---|
| 명령을 입력하는 곳 | 터미널 | PowerShell |
| 개인 설정 폴더 | `~/.claude` | `C:\Users\내이름\.claude` |
| 글에 나오는 `~` | 내 홈 폴더 | `C:\Users\내이름` |

### 2-1. Claude Code
macOS는 터미널에 다음 명령을 입력합니다.
```bash
curl -fsSL https://claude.ai/install.sh | bash
```
Windows는 PowerShell에 다음 명령을 입력합니다. 관리자 권한은 필요 없습니다.
```powershell
irm https://claude.ai/install.ps1 | iex
```
새 창을 연 뒤 다음 명령은 둘 다 같습니다.
```bash
claude --version   # 버전이 나오면 설치 성공
claude             # 처음 한 번 로그인
```
Windows에서 `claude`를 찾지 못한다고 나오면 설치 폴더(`C:\Users\내이름\.local\bin`)가 PATH에 있는지 확인합니다.

### 2-2. GitHub 연결
[GitHub CLI](https://cli.github.com)를 설치한 뒤 `gh auth login`을 실행합니다.

### 2-3. 스킬
Claude Code 안에서 다음 두 줄을 한 줄씩 입력합니다. macOS와 Windows가 같습니다.
```
/plugin marketplace add mummoops/annex-kit
/plugin install annex@annex
```
설치한 뒤 새 대화를 열고 **"설정 시작"**이라고 입력합니다. 모델 나눠 쓰기, 프로젝트 시작 규칙, GitHub 준비를 한 가지씩 물어보고 대신 적용합니다. 설정 파일을 고칠 때 허락 창이 뜨면 **허용**을 누릅니다. 설치 전에 내용을 보고 싶으면 [`skills` 폴더](skills/)를 읽습니다.

## 3. 기본 사용법
프로젝트 폴더에서 `claude`를 실행하고, 평소 말투로 요청합니다.

| 순서 | 요청 예 | 결과 |
|---|---|---|
| 0. 설정(처음 한 번) | "설정 시작" | 내 컴퓨터 설정을 한 가지씩 물어보고 적용합니다. |
| 1. 시작 | "프로젝트 시작" | 브레인을 만듭니다. |
| 2. 자료 넣기 | "이 자료 넣어 줘" | 원본을 저장하고 위키를 씁니다. |
| 3. 작업 | "이 화면 고쳐 줘" | 파일을 고치고 결과를 알려 줍니다. |
| 4. 보관 | "커밋하고 올려 줘" | 변경 내용을 저장소에 올립니다. |

## 4. 확인과 자주 하는 실수
### 확인
- [ ] `claude --version`이 버전을 보여 줍니다.
- [ ] 브레인의 `wiki/index.md`에 페이지가 있습니다.
- [ ] GitHub 저장소가 비공개입니다.

### 자주 하는 실수
- Windows에서 `irm`을 찾을 수 없다고 나오면 CMD에서 연 것입니다. PowerShell을 엽니다.
- 프로젝트 폴더가 아닌 곳에서 실행하면 `CLAUDE.md`의 규칙이 적용되지 않습니다.
- 비밀번호나 개인정보가 든 파일을 올리면 지워도 기록에 남습니다.

문제가 있으면 `claude doctor`로 점검합니다.

## 5. 심화 학습
- [처음 30분 실습](ONBOARDING.md)
- [모델 나눠 쓰기](../wiki/concepts/모델-설정.md)
- [GitHub로 프로젝트 관리하기](../wiki/concepts/깃헙-관리.md)
- [휴대폰으로 작업하기](../wiki/concepts/원격-작업.md)
- [계정 나누기와 동시 작업](../wiki/concepts/계정-병렬.md)
