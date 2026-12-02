# 토요일 실습 · 다중 LLM 챗봇

**일상 질문**을 누르면 OpenAI가 답하고 **코딩 질문**을 누르면 Claude가 답합니다. **자유 질문**에서는 모델이 질문을 읽고 일상 질문인지 코딩 질문인지 판단합니다. 먼저 기본 샘플 모드에서 화면과 기능을 살펴보세요. API 키를 발급받으면 실제 답변을 받아보세요.

```mermaid
flowchart LR
    UI["Streamlit에서 질문하기"]
    UI -->|일상 질문| Daily["OpenAI로 답변"]
    UI -->|코딩 질문| Coding["Claude로 답변"]
    UI -->|자유 질문| Router["OpenAI가 질문 유형 판별"]
    Router -->|일상| Daily
    Router -->|코딩| Coding
    Daily --> Result["화면에 답변과 사용한 모델 표시"]
    Coding --> Result
```

## 1. 준비물

| 준비물 | 용도 |
|---|---|
| [Python 3.11](https://www.python.org/downloads/) | 최소 3.11 이상, 실습 기준 3.11입니다. Windows Python 3.11.9에서 확인했습니다. |
| [VS Code](https://code.visualstudio.com/)와 브라우저 | 코드를 읽고 터미널에서 실행합니다. 채팅은 브라우저에서 합니다. |
| OpenAI·Anthropic API 키 | 실제 API를 호출할 때 필요합니다. 샘플 모드는 바로 써 볼 수 있습니다. |

`venv`는 이 프로젝트 전용 Python 공간입니다. `requirements.txt`에 적힌 패키지는 이 공간에 설치합니다. `.env`는 두 API 키를 보관하는 파일입니다.

## 2. 설치하고 실행하기

VS Code에서 `demos/week-01-saturday-chatbot` 폴더를 열고 **터미널 → 새 터미널**을 선택하세요. `app.py`와 `requirements.txt`가 있는 폴더에서 아래 명령을 한 줄씩 실행하세요.

### Windows · PowerShell

```powershell
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8515
```

3.12 이상을 쓴다면 설치 명령의 `3.11`을 내 버전(`py -3.12`, `python3.12`)으로 바꿔 실행하세요. 3.10 이하는 `langchain-core`가 설치되지 않으니 3.11 이상을 먼저 설치하세요.

터미널이 `py`를 인식하지 못하면 `python --version`으로 3.11이 나오는지 확인하세요. 버전이 맞으면 첫 두 줄의 `py -3.11`을 `python`으로 바꿔 실행하세요.

### Mac · Terminal

```bash
python3.11 --version
python3.11 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8515
```

브라우저에서 [127.0.0.1:8515](http://127.0.0.1:8515/)를 열고 왼쪽 **실행 방식**이 **샘플**인지 확인하세요. 실행 중인 터미널에서 `Ctrl+C`를 누르면 서버가 멈춥니다.

설치가 막히면 Claude Code에서 `/setup-chatbot-env`를 실행하세요.

## 3. 화면에서 먼저 해보기

1. **일상 질문**에서 `점심에 김밥을 먹었어. 다음 끼니는 뭐가 좋을까?`라고 입력하세요.
2. 같은 모드에서 `앞에서 내가 뭐 먹었다고 했지?`라고 물어보세요. 샘플 답변에서 모델에 함께 보낸 이전 질문을 확인하세요.
3. **자유 질문**에서 `파이썬 함수 예시를 보여줘`라고 보내고 답변 아래에서 판별 결과와 답변에 쓴 모델을 확인하세요. 샘플 모드에서는 간단한 규칙으로 질문 유형을 고르고 실제 API 모드에서는 OpenAI가 판별합니다.
4. **프롬프트 A/B** 탭에서 **두 답변 비교하기**를 누르세요. 같은 질문과 모델을 쓰고 시스템 프롬프트만 바꿨을 때 답변이 어떻게 달라지는지 비교하세요. 실제 답변은 API 호출 모드에서 비교합니다.

답변 아래 **프롬프트 보기**도 열어보세요. **시스템 프롬프트**에는 모델이 맡을 역할과 답변 기준이 들어 있습니다. **유저 프롬프트**는 내가 입력한 질문입니다. 같은 유형의 최근 대화를 최대 세 쌍까지 질문과 함께 보냅니다. 페이지를 새로고침하면 새 대화가 시작됩니다.

## 4. 실제 API 키 연결하기

1. `.env.example`을 복사해 같은 폴더에 `.env`라는 이름으로 저장하세요. 이미 `.env`가 있으면 그 파일을 여세요.
2. [OpenAI API 키](https://platform.openai.com/api-keys)와 [Anthropic API 키](https://platform.claude.com/settings/keys)를 아래 줄의 `=` 뒤에 붙여넣고 저장하세요. `.env`는 각자 컴퓨터에 보관합니다.

   ```dotenv
   OPENAI_API_KEY=
   ANTHROPIC_API_KEY=
   ```

3. 앱이 실행 중이면 `Ctrl+C`로 멈춘 뒤 같은 실행 명령으로 다시 켜세요. 왼쪽 **실행 방식**에서 **API 호출**을 선택하면 실제 모델에 요청을 보냅니다.

일상 질문에는 OpenAI 키를 쓰고 코딩 질문에는 Anthropic 키를 씁니다. 자유 질문은 유형을 가르고 답변하는 데 두 키가 필요합니다. 실제 API를 쓸 때 일상 질문과 코딩 질문은 각각 한 번 호출합니다. 자유 질문은 판별할 때 한 번, 답변할 때 한 번 호출합니다.

## 5. 기능 하나씩 코드로 보기

`examples/`에서 앱에 붙이기 전의 코드를 기능별로 살펴보세요. 아래 명령의 `python`은 위에서 설치할 때 쓴 가상환경 Python입니다. Windows에서는 `.\.venv\Scripts\python.exe`, Mac에서는 `./.venv/bin/python`으로 바꿔 실행하세요.

| 파일 | 실행 명령 | 어디를 보면 되나요? |
|---|---|---|
| [01 · OpenAI SDK 첫 호출](examples/ex01_hello_llm.py) | `python -m examples.ex01_hello_llm` | 코드에 모델과 질문을 적고 답을 콘솔에 출력합니다. 키는 `.env`에서 읽습니다. `examples` 폴더에서 `python ex01_hello_llm.py`로 실행해도 됩니다. |
| [02 · LangChain 첫 호출](examples/ex02_hello_llm_langchain.py) | `python -m examples.ex02_hello_llm_langchain` | 01과 같은 모델에 같은 질문을 `invoke()`로 보냅니다. **키를 넣은 파일은 GitHub에 올리지 마세요.** |
| [03 · OpenAI·Claude API](examples/ex03_llm_call.py) | `python -m examples.ex03_llm_call openai` 또는 `python -m examples.ex03_llm_call claude` | 각 회사의 SDK에 지시와 질문을 보내고 답을 받습니다. 선택한 API의 키가 필요합니다. |
| [04 · 메모리 유무 비교](examples/ex04_memory_compare.py) | `python -m examples.ex04_memory_compare` 또는 `python -m examples.ex04_memory_compare --demo` | 보낸 메시지 목록을 보고 이름을 기억하는지 비교합니다. 키가 없으면 샘플 답을 보여 줍니다. |
| [05 · LangChain 단계별 호출](examples/ex05_langchain_steps.py) | `python -m examples.ex05_langchain_steps` | 템플릿 → 모델 → 답 순서로 한 단계씩 호출합니다. |
| [06 · LangChain LCEL](examples/ex06_langchain_pipeline.py) | `python -m examples.ex06_langchain_pipeline` | LCEL(`\|`로 단계를 잇는 LangChain 문법)로 `prompt \| model`처럼 템플릿과 모델을 연결합니다. 예제 모델이 전달받은 메시지를 보여 줍니다. |
| [07 · LCEL 전후 비교](examples/ex07_lcel_compare.py) | `python -m examples.ex07_lcel_compare` | 같은 입력으로 두 방식을 실행해 핵심 코드와 결과를 나란히 보여 줍니다. |
| [08 · LLM 옵션](examples/ex08_langchain_options.py) | `python -m examples.ex08_langchain_options` | `temperature`, `top_p`, `top_k`, 추론 강도(`reasoning`·`effort`), `max_tokens`가 API 요청에 어떤 값으로 들어가는지 출력합니다. 모델별로 받지 않는 옵션도 알려 줍니다. |
| [08-1 · OpenAI 옵션 (왕초보)](examples/ex08_1_openai_options.py) | `python -m examples.ex08_1_openai_options` | `temperature`, `top_p`, `max_tokens`를 코드에 직접 적고 GPT-4.1 mini를 호출합니다. 줄마다 쉬운 주석이 있습니다. |
| [08-2 · Claude 옵션 (왕초보)](examples/ex08_2_claude_options.py) | `python -m examples.ex08_2_claude_options` | `temperature`, `top_k`, `max_tokens`를 코드에 직접 적고 Claude Haiku 4.5를 호출합니다. 8-1과 나란히 비교해 보세요. |
| [08-3 · LangChain을 쓰는 이유](examples/ex08_3_langchain_benefits.py) | `python -m examples.ex08_3_langchain_benefits` | ① 회사를 바꿔도 같은 호출 코드 ② OpenAI가 실패하면 Claude로 자동 전환(`with_fallbacks`) ③ 답을 파이썬 객체로 받기(`with_structured_output`)를 차례로 실행합니다. |
| [09 · 대화 메모리](examples/ex09_memory.py) | `python -m examples.ex09_memory` | 일상 대화와 코딩 대화 중 지금 답변에 함께 보낼 이전 대화를 고릅니다. |
| [10 · LangGraph 분기](examples/ex10_routing.py) | `python -m examples.ex10_routing` | 모드를 직접 골랐을 때와 질문 유형을 판별한 뒤에 각각 어떤 답변 노드로 가는지 보여 줍니다. |
| [11 · Streamlit 화면 배치](examples/ex11_streamlit_layout.py) | `python -m streamlit run examples/ex11_streamlit_layout.py` | LLM 없이 헤더, 사이드바, 섹션, 카드, 탭, 버튼, 입력창, 모달, 토스트, 푸터를 배치한 화면입니다. 교안의 화면 용어가 어떤 함수인지 확인합니다. |

[app.py](app.py)는 위 기능을 채팅 화면에 연결합니다. **자유 질문**이 들어오면 실제 분류 모델을 호출합니다. `python -m unittest`를 실행하면 분기 횟수와 함께 보내는 최근 대화의 범위를 확인할 수 있습니다. A/B 입력이 제대로 전달되는지도 확인할 수 있습니다.

## 사용한 패키지

[requirements.txt](requirements.txt)에 적힌 패키지는 한 번만 설치하면 됩니다.

| 패키지 | 맡는 일 |
|---|---|
| `streamlit` | 채팅 화면, 버튼, 세션에 대화 보관 |
| `langchain-core`, `langchain-openai`, `langchain-anthropic` | 프롬프트 템플릿, OpenAI·Claude 모델 연결 |
| `langgraph`, `pydantic` | 질문 경로 선택과 판별 결과의 형식 검사 |
| `openai`, `anthropic` | 기능별 예제에서 각 API를 직접 호출 |
| `python-dotenv` | `.env`에 둔 키를 실행 환경으로 읽기 |

이 실습은 로컬 실행을 기준으로 준비했습니다. Streamlit은 브라우저와 Python 서버가 WebSocket으로 연결된 동안 대화를 유지합니다. [Streamlit 서버 구조](https://docs.streamlit.io/develop/concepts/architecture/architecture)
