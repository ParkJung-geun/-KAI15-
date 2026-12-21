# 역할별 RAG 챗봇 PoC

표준 라이브러리만 씁니다. 설치할 패키지가 없습니다. Python 3.11 이상이면 됩니다.

## 실행

```powershell
cd demos\poc-role-rag-chatbot
python -m unittest test_pipeline        # 단위 테스트 (키 불필요)
python evaluate.py                      # 평가 지표 JSON 출력
python server.py                        # http://127.0.0.1:8000
```

8000번 포트가 이미 사용 중이면 다른 포트로 띄웁니다.

```powershell
$env:PORT = "8001"; python server.py
```

## 키 설정 (선택)

```powershell
$env:OPENAI_API_KEY = "sk-..."
$env:ANTHROPIC_API_KEY = "sk-ant-..."
$env:OPENAI_MODEL = "gpt-4.1-mini"          # 기본값
$env:ANTHROPIC_MODEL = "claude-sonnet-5-5"  # 기본값
```

키가 없으면 고정 응답으로 동작합니다. 화면 상단과 응답의 `mocked` 값으로 어느 모드인지 확인할 수 있습니다.

## 가상 문서와 권한

| 코드 | 문서 | 열람 가능 역할 |
|---|---|---|
| A | 출장비 안내 | 일반 직원, 인사팀 |
| B | 팀별 연봉표 | 인사팀 |
| C | 연차 규정 | 일반 직원, 인사팀 |
| - | 게스트 | 없음 |

권한 표는 [docs_data.py](docs_data.py)에 있고, 서버가 주제별로 확인합니다. 권한 없는 문서의 본문과 출처는 OpenAI와 Claude 요청에 들어가지 않습니다.

## 처리 순서

1. OpenAI가 같은 질문을 3번 분류합니다. AB와 BA는 같은 조합으로 셉니다. 두 표 이상인 조합만 선택하고, 없으면 질문을 다시 적으라고 안내합니다.
2. 서버가 역할별 권한을 확인합니다. 답할 항목이 없으면 3·4단계를 건너뜁니다.
3. OpenAI가 허용된 근거만 보고 항목별 답변과 출처 ID를 JSON으로 씁니다.
4. Claude가 항목별로 답변 여부, 근거 일치, 출처 적합성을 판정합니다.
5. 실패한 항목만 OpenAI가 한 번 고쳐 쓰고, Claude가 다시 평가합니다. 또 실패하거나 평가할 수 없으면 보류합니다.

## 평가 지표 (`python evaluate.py`)

- `classification_accuracy`: 분류 선택 조합이 정답과 같은 비율 (질문 × 역할)
- `partial_success_rate`: 허용과 거부가 섞인 요청에서 허용 항목은 답변, 거부 항목은 보류된 비율
- `first_pass_rate`: 첫 Claude 평가 통과율
- `repair_pass_rate`: 첫 평가 실패 후 수정본이 다시 통과한 비율
- `denied_document_exposures`: 권한 없는 문서 본문이 모델 요청에 포함된 건수
- `model_calls`, `response_time`: 모델 호출 수와 응답 시간

고정 응답 모드의 수치는 파이프라인 동작 확인용입니다. 실제 모델 성능은 키를 넣고 실행해야 나옵니다. 실제 키로 돌리면 질문 7개 × 역할 3개 조합마다 여러 번 호출하므로 비용이 듭니다.

## 고정 응답의 한계

- 고정 분류기는 키워드 규칙이라 분류 정확도가 100%로 나옵니다. 실제 정확도가 아닙니다.
- 고정 초안은 시연용으로 A 주제 첫 초안에 잘못된 출처 ID(`A-9`)를 넣습니다. 그래서 수정 후 통과 경로가 실행됩니다.

## 파일

- [docs_data.py](docs_data.py): 가상 문서와 권한
- [llm_clients.py](llm_clients.py): OpenAI·Claude 호출과 고정 응답
- [pipeline.py](pipeline.py): 투표, 권한 확인, 생성, 평가, 수정
- [server.py](server.py): 로컬 서버 (127.0.0.1)
- [static/index.html](static/index.html): 화면
- [evaluate.py](evaluate.py): 평가 지표 출력
- [test_pipeline.py](test_pipeline.py): 단위 테스트
