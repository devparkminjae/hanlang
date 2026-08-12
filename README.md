# Hangook어 Text Minjae Language Html (V1)

**Hangook어 Text Minjae Language Html**은 한국어 구어체 문장을 코드로 실행하는 실험적 프로그래밍 언어입니다. 파일 확장자는 HTML과 구별되는 **`.nothtml`**이며, Python으로 만든 인터프리터가 문장을 한 줄씩 해석하고 실행합니다.

이 저장소는 언어의 **V1 참조 구현**입니다. 현재는 변수, 입출력, 계산과 한 줄씩 실행하는 터미널(REPL)을 제공합니다. 자세한 언어 문법은 별도 문서에서 관리할 수 있도록 이 README에서는 구현 구조와 사용 방법을 중심으로 설명합니다.

## 특징

- 한국어 문장 형태의 명령을 실행합니다.
- 함수 이름마다 서로 다른 문장 패턴을 정의할 수 있습니다.
- `.nothtml` 소스 파일을 실행할 수 있습니다.
- 파일 없이 실행하면 한 줄씩 실행하는 터미널이 열립니다.
- 변수 상태는 같은 실행 중 계속 유지됩니다.
- 문법 오류는 줄 번호와 함께 보여 주며, 터미널 모드에서는 오류가 나도 계속 사용할 수 있습니다.
- 외부 패키지 없이 Python 표준 라이브러리만 사용합니다.

## 필요한 것

- Python **3.10 이상**
- Git (GitHub에서 내려받을 때)

Python 버전 확인:

```bash
python3 --version
```

## 다른 사람이 GitHub에서 사용하는 방법

### 1. 저장소 내려받기

GitHub 저장소 주소에서 `<GitHub-사용자이름>`과 `<저장소이름>`을 실제 값으로 바꿉니다.

```bash
git clone https://github.com/<GitHub-사용자이름>/<저장소이름>.git
cd <저장소이름>
```

### 2. 설치하기

아래 명령은 이 프로젝트를 현재 Python 환경에 설치하고 `hangook-text-minjae-language-html` 실행 명령을 만듭니다.

```bash
python3 -m pip install .
```

개발자가 코드를 수정하면서 사용할 때는 다음 명령을 씁니다. 수정한 Python 코드가 다시 설치하지 않아도 반영됩니다.

```bash
python3 -m pip install -e .
```

### 3. `.nothtml` 파일 실행하기

```bash
hangook-text-minjae-language-html examples/hello.nothtml
```

만약 위 명령을 찾지 못하면 설치 없이 아래처럼 실행할 수 있습니다.

```bash
PYTHONPATH=src python3 -m hangook_text_minjae_language_html examples/hello.nothtml
```

### 4. 한 줄씩 쓰는 터미널 모드

파일 이름 없이 실행하면 REPL(Read–Eval–Print Loop) 모드가 열립니다. 입력한 한 줄을 바로 해석하고 실행한 뒤 다음 줄을 받습니다.

```bash
hangook-text-minjae-language-html
```

설치하지 않았다면:

```bash
PYTHONPATH=src python3 -m hangook_text_minjae_language_html
```

터미널 안에서 사용할 수 있는 명령:

| 입력 | 역할 |
| --- | --- |
| 일반 `.nothtml` 문장 | 즉시 실행 |
| `:help` | 간단한 도움말 |
| `:exit` 또는 `:quit` 또는 `종료` | 터미널 종료 |

오류가 난 문장은 실행되지 않지만, 이미 만들어진 변수와 값은 유지되고 다음 문장을 계속 입력할 수 있습니다.

## 프로젝트 구조

```text
.
├── README.md                         # 프로젝트 소개, 설치 및 구조 문서
├── pyproject.toml                    # Python 패키지 정보와 실행 명령 설정
├── examples/
│   ├── hello.nothtml                 # 파일 실행 예제
│   └── input.nothtml                 # 입력 예제
├── src/
│   └── hangook_text_minjae_language_html/
│       ├── __init__.py               # 공개 Python API
│       ├── __main__.py               # python -m ... 실행 진입점
│       ├── cli.py                    # 파일 실행과 터미널 모드
│       ├── runtime.py                # 실행 상태, 값 평가, 오류 처리
│       └── builtins.py               # 함수별 문장 패턴과 실제 동작
└── tests/
    ├── test_runtime.py               # 언어 실행 규칙 테스트
    └── test_cli.py                   # 터미널 모드 테스트
```

## 코드가 동작하는 방식

이 구현은 복잡한 자연어 이해 모델이 아니라, **정확히 정한 문장 패턴을 함수마다 등록하는 인터프리터**입니다. 따라서 같은 어미를 모든 명령이 공유할 필요가 없고, 함수마다 필요한 조사·단어·순서를 독립적으로 정할 수 있습니다.

실행 흐름은 다음과 같습니다.

```text
.nothtml 파일 또는 터미널 한 줄
              ↓
cli.py: 입력을 Interpreter에 전달
              ↓
runtime.py: run_line()이 등록된 문장 패턴을 순서대로 확인
              ↓
builtins.py: 맞는 Builtin의 정규표현식 패턴 선택
              ↓
builtins.py: 조사로 구분된 인자를 뽑아 실행 함수 호출
              ↓
runtime.py: 변수 저장 / 값 평가 / 출력 / 오류 처리
```

### `cli.py` — 사용자와 만나는 부분

`cli.py`는 두 실행 방식을 담당합니다.

- **파일 모드**: 지정한 `.nothtml` 파일 전체를 읽어 실행합니다.
- **터미널 모드**: 파일 이름이 없거나 `--repl`을 넣으면 한 줄씩 입력받습니다.

터미널 모드는 `Interpreter` 객체를 한 번만 만들고 계속 재사용합니다. 그래서 앞줄에서 만든 변수를 뒷줄에서 사용할 수 있습니다. 문법 오류는 화면에 출력하고 루프를 종료하지 않습니다.

### `runtime.py` — 실행 엔진

`Interpreter`가 프로그램 실행 중의 상태를 관리합니다.

- `variables`: 변수 이름과 실제 값을 저장하는 딕셔너리입니다.
- `run(source)`: 여러 줄짜리 파일을 줄 단위로 실행합니다. 빈 줄과 `#`으로 시작하는 주석은 건너뜁니다.
- `run_line(line, line_number)`: 한 문장을 내장 함수 패턴과 비교합니다.
- `evaluate(text)`: 문자열, 정수, 실수, 참/거짓, 변수 이름을 실제 Python 값으로 바꿉니다.
- `calculate(...)`: 더하기와 곱하기를 실행합니다. 문자열 더하기는 이어 붙이기이고, 숫자 계산과 문자열 계산을 섞으면 오류입니다.
- `reciprocal(...)`: 숫자의 역수를 계산합니다. 0 또는 문자열은 오류입니다.

오류는 `LanguageRuntimeError` 하나로 통일합니다. 실행 중 발생한 오류에는 소스 줄 번호가 덧붙기 때문에, 파일에서 문제가 난 위치를 찾을 수 있습니다.

### `builtins.py` — 언어 문법 등록표

이 파일이 V1 언어 문법의 핵심입니다.

`Builtin` 하나는 다음 네 가지를 묶습니다.

| 항목 | 의미 |
| --- | --- |
| `name` | 함수 이름. 오류 안내와 문서 구분에 사용 |
| `pattern` | 해당 문장이 따라야 하는 정규표현식 패턴 |
| `action` | 패턴이 맞았을 때 실행할 Python 함수 |
| `help_text` | 문법 오류가 났을 때 보여 줄 사용 안내 |

예를 들어 어떤 문장을 입력하면 `pattern`이 변수 이름과 값 부분을 이름 붙은 그룹(`name`, `value` 등)으로 가져옵니다. `action` 함수는 그 값을 `runtime.py`의 `evaluate()`에 넘기거나 변수 공간에 저장합니다.

이 구조의 장점은 새로운 기능을 추가할 때 기존 실행 엔진을 크게 바꾸지 않아도 된다는 점입니다. 새 함수는 보통 다음 순서로 추가합니다.

1. `builtins.py`에 실행 함수(action)를 만듭니다.
2. 원하는 한국어 문장 순서를 정규표현식 `pattern`으로 적습니다.
3. `Builtin(...)`을 `BUILTINS` 목록에 등록합니다.
4. 값 종류나 계산 규칙이 새로 필요하면 `runtime.py`에 안전하게 추가합니다.
5. `tests/`에 정상 실행과 오류 상황 테스트를 추가합니다.

### `pyproject.toml` — 설치 가능한 프로그램으로 만드는 설정

`pyproject.toml`은 이 프로젝트가 Python 패키지임을 알려 줍니다.

- `project.name`: 패키지 이름
- `requires-python`: 지원하는 최소 Python 버전
- `project.scripts`: 설치 후 사용할 터미널 명령
- `package-dir`: 실제 Python 코드가 `src/` 아래에 있음을 지정

이 설정 덕분에 사용자는 Python 파일을 직접 열지 않고 `pip install .` 후 명령 하나로 언어를 실행할 수 있습니다.

## 개발과 테스트

모든 자동 테스트 실행:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

테스트는 다음을 확인합니다.

- 변수 대입과 출력
- 입력 후 변수 저장
- 숫자 계산과 문자열 이어 붙이기
- 뒤집기(역수) 동작
- 문자열에 허용되지 않는 계산의 오류 처리
- 존재하지 않는 변수의 오류와 줄 번호
- 터미널에서 오류 후에도 다음 문장을 계속 실행하는지

## GitHub에 올리는 방법

### GitHub 웹사이트에서 빈 저장소 만들기

1. [GitHub](https://github.com)에 로그인합니다.
2. 오른쪽 위 `+` → **New repository**를 선택합니다.
3. 저장소 이름을 정합니다. 예: `hangook-text-minjae-language-html`
4. 공개하려면 **Public**, 개인용이면 **Private**을 선택합니다.
5. 이 폴더에는 이미 README가 있으므로, GitHub에서 README를 새로 만들지 않고 **Create repository**를 누릅니다.

### 내 컴퓨터의 V1을 연결해 올리기

프로젝트 폴더에서 아래를 실행합니다. `<GitHub-사용자이름>`과 `<저장소이름>`은 본인의 값으로 바꿉니다.

```bash
cd /Users/SNUE/Documents/Codex/2026-08-12/referenced-chatgpt-conversation-this-is-an
git init
git add README.md pyproject.toml src examples tests .gitignore
git commit -m "Release Hangook어 Text Minjae Language Html V1"
git branch -M main
git remote add origin https://github.com/<GitHub-사용자이름>/<저장소이름>.git
git push -u origin main
```

GitHub 로그인을 요청하면 브라우저 인증 또는 Personal Access Token을 사용합니다. `git push`가 끝나면 저장소 페이지를 새로고침해서 파일이 보이는지 확인합니다.

### 이후 수정 사항 올리기

```bash
git add README.md src tests examples
git commit -m "Describe what changed here"
git push
```

## 다음 버전에서 확장하기 좋은 부분

- 비교와 조건문
- 반복문
- 사용자 정의 함수
- 목록·딕셔너리 같은 복합 값
- 주석과 여러 줄 문장 규칙의 확장
- 정규표현식 기반 문법을 토큰/파서 구조로 발전
- 언어 문법 전용 문서 및 변경 기록(CHANGELOG)

## 라이선스

아직 라이선스 파일이 없습니다. 다른 사람이 자유롭게 복사·수정·배포하게 하려면 GitHub 공개 전 `LICENSE` 파일을 추가하고 MIT License 같은 라이선스를 선택하세요. 라이선스가 없으면 기본적으로 다른 사람의 재사용 권한은 명확하지 않습니다.
