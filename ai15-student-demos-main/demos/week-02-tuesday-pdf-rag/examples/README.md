# PDF RAG 입문 실습

[실습 준비](../README.md#준비)를 마친 뒤 `demos/week-02-tuesday-pdf-rag`에서 실행합니다. 질문은 “튀김하고 남은 식용유는 어디에 버려요?”입니다.

Git Bash에서 `(.venv)`가 켜져 있으면 `python examples/01_chunk.py`로 시작하세요. 이미 `examples` 안에 있으면 `python 01_chunk.py`를 실행하세요. 두 위치에서 실행해도 02번은 같은 벡터 DB에 저장합니다.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B examples/01_chunk.py
.\.venv\Scripts\python.exe -X utf8 -B examples/02_store.py
.\.venv\Scripts\python.exe -X utf8 -B examples/03_search.py
.\.venv\Scripts\python.exe -X utf8 -B examples/05_check.py
```

| 단계 | 확인할 출력 |
|---|---|
| [01 청크·임베딩](01_chunk.py) | PDF 8쪽 청크 원문과 임베딩 숫자 384개를 배열로 출력 |
| [02 벡터 DB 저장](02_store.py) | `basics-vectors.sqlite3`에 청크 43개 저장 |
| [03 벡터 검색과 원문 보기](03_search.py) | `TOP_K`는 후보 수, `MAX_DISTANCE`는 거리 상한. `PAGE = 8`로 바꾸면 8쪽에 걸친 청크 안에서 검색 |
| [05 Self-RAG 답변 점검](05_check.py) | 근거와 배출 장소가 모두 있으면 출력. 초안을 `전용수거함에 배출합니다.`로 바꿔 비교 |

01~03은 직접 따라 합니다. 05는 문자열 비교로 답변 점검의 흐름을 보여 줍니다. API 키는 필요 없습니다.

03은 거리 기준을 통과한 건수와 후보 전체를 함께 출력합니다. `MAX_DISTANCE`를 `0.150`에서 `0.100`으로 내리면 기준을 더 엄격하게 적용합니다.

## 선택 · 권한 메타데이터

[08번](08_metadata.py)은 02에서 저장한 벡터 두 개에 실습용 권한을 붙입니다. 공개 사용자는 `8:8`만, 강사는 `8:8`과 `3:2`를 봅니다. 콘솔에 청크 ID·쪽·권한과 384차원 벡터의 앞 숫자 5개가 나옵니다.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B examples/08_metadata.py
```

## 선택 · 하이브리드 검색

[`search_pdf.py`](../search_pdf.py)는 BM25 키워드 순위와 벡터 순위를 RRF로 합칩니다. 합친 순위의 상위 8개를 BGE에 넘겨 질문과 원문을 함께 평가합니다.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B search_pdf.py
```

## 선택 · LangGraph 분기

[06번](06_langgraph.py)은 문서 한 줄을 찾고 초안을 만든 뒤 검사 결과에 따라 답변하거나 보류합니다. 일반 배출 질문에는 장소 종류를 안내하고, 아파트 수거함 위치 질문에는 “자료에 없어요.”라고 답합니다.

```powershell
.\.venv\Scripts\python.exe -m pip install langgraph==1.2.25
.\.venv\Scripts\python.exe -X utf8 -B examples/06_langgraph.py
```

[07번](07_langgraph_sqlite.py)은 02에서 만든 SQLite DB의 청크를 03의 함수로 검색합니다. 거리 기준을 통과한 원문은 답변과 PDF 쪽을 출력하고, 특정 아파트의 수거함 위치는 보류합니다.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B examples/07_langgraph_sqlite.py
```

[이전 심화 실습 11개와 실행 기록](https://github.com/DevYeop/ai15-student-demos/tree/54c7aa5/demos/week-02-tuesday-pdf-rag/examples)
