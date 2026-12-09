# 수요일 · Qdrant와 혼합 검색

**“튀김하고 남은 식용유는 어디에 버려요?”**를 화요일과 같은 PDF와 E5 모델로 검색합니다. Qdrant는 Python 프로세스 안에서 실행합니다. API 키와 Docker 설치는 필요 없습니다.

## 준비

Python 3.13과 Node.js 24를 사용합니다. VS Code에서는 **파일 → 폴더 열기**로 `demos/week-02-wednesday-qdrant` 폴더를 여세요. 이 폴더에서 처음 한 번만 수요일 가상환경을 만들고 패키지를 설치합니다. `.venv`가 이미 있으면 패키지 설치 명령만 실행하세요.

**PowerShell**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Git Bash (Windows)**

```bash
py -3.13 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
```

`python --version`이 3.13이라면 `python -m venv .venv`로 만들어도 됩니다. `py -3.13`이 Python을 찾지 못하면 `py -0p`에서 3.13의 이름을 확인하세요. 이름이 `Astral/CPython3.13.18`로 표시되면 `py -V:Astral/CPython3.13.18 -m venv .venv`로 실행합니다.

화요일 폴더의 `recycling.pdf`, `.models/`와 Node.js 패키지를 함께 씁니다. 01-1~01-3은 PDF에서 청크와 벡터를 새로 만듭니다. 02~06은 화요일 `basics-vectors.sqlite3`을 읽기 전용으로 엽니다.

화요일 자료가 아직 없다면 [화요일 실습 준비](../week-02-tuesday-pdf-rag/README.md#준비)에서 Node.js 패키지 설치와 PDF 다운로드를 따라 하세요. DB가 없다면 아래 안내에 따라 수요일 `.venv`의 Python을 쓸 수 있게 한 뒤 수요일 폴더에서 `python ../week-02-tuesday-pdf-rag/examples/02_store.py`를 실행합니다. E5와 BGE 파일은 없을 때 각각 처음 사용하는 예제에서 화요일 `.models/`로 내려받습니다.

## 실행

Windows의 VS Code에서 **터미널 → 새 터미널**을 엽니다. 이 폴더에서 새로 여는 Git Bash와 PowerShell은 `.venv`의 Python을 먼저 찾습니다. 프롬프트에 `(.venv)`가 없어도 `python -c "import sys; print(sys.executable)"`의 경로가 `week-02-wednesday-qdrant\.venv\Scripts\python.exe`로 끝나면 준비가 된 상태입니다.

이미 열린 Git Bash 탭에서 이어서 실행하려면 수요일 폴더에서 `source .venv/Scripts/activate && export PYTHONUTF8=1`을 입력하세요. 탭이 `examples` 폴더에 있다면 `source ../.venv/Scripts/activate && export PYTHONUTF8=1`을 입력하고 `python 01-1_fixed.py`로 확인합니다.

VS Code 밖에서는 수요일 폴더에서 가상환경을 켭니다. Git Bash에서는 `source .venv/Scripts/activate && export PYTHONUTF8=1`을, PowerShell에서는 `.\.venv\Scripts\Activate.ps1`을 실행하세요. PowerShell의 실행 정책 때문에 막히면 각 예제 명령의 `python` 자리에 `.\.venv\Scripts\python.exe`를 씁니다.

수요일 폴더에서 예제 8개를 순서대로 실행하세요.

```text
python examples/01-1_fixed.py
python examples/01-2_structure.py
python examples/01-3_semantic.py
python examples/02_bm25.py
python examples/03_rrf.py
python examples/04_rerank.py
python examples/05_qdrant.py
python examples/06_payload.py
```

편집기에서 **Run Python File**로 실행하려면 Microsoft의 **Python** 확장을 설치하세요. 명령 팔레트(`Ctrl+Shift+P`)에서 **Python: Select Interpreter**를 열어 `.venv\Scripts\python.exe`를 고른 뒤 `examples`에서 예제 파일을 열고 오른쪽 위 **Run Python File**을 누릅니다.

## 콘솔에서 볼 결과

### 01 청킹

| 예제 | 콘솔에서 볼 경계 | Qdrant 저장과 검색 |
|---|---|---|
| 01-1 고정 길이 | 8쪽의 907자를 160자씩 자릅니다. `[320:480]`의 양쪽에서 끊긴 문구를 보세요. | 6개 · 식용유 질문 1위 `8:fixed-3` |
| 01-2 문서 구조 · 표 | 8쪽 표의 한 행에서 품목과 배출요령을 함께 읽습니다. | 10개 · 식용유 질문 1위 `8:8` |
| 01-2 문서 구조 · 문단 | 표가 없는 7쪽에서 ‘비고’ 제목을 남기고 번호가 붙은 두 문단을 자릅니다. | 2개 · 무색 PET병 질문 1위 `7:note-1` |
| 01-3 의미 기반 | 8쪽 비고의 이웃 문장 유사도 `0.837`, `0.861`, `0.858`이 모두 기본 임계값 `0.75` 이상입니다. 문장 네 개를 함께 담습니다. | 1개 · 식용유 질문 1위 `8:semantic-1` (`0.819`) |

세 방식 모두 E5로 청크와 질문을 벡터로 바꾼 뒤 Qdrant 검색 결과를 미리 봅니다. Qdrant에 벡터를 넣고 찾는 코드는 05에서 살펴봅니다. 고정 길이는 8쪽 전체 텍스트, 구조는 표 셀과 7쪽 문단, 의미 기반은 8쪽 비고를 읽습니다. 검색 결과에는 청킹 방식과 함께 추출 범위와 읽기 순서도 영향을 줍니다.

01-3은 번호 항목을 문장 단위로 읽고 이웃 문장의 유사도가 임계값보다 낮을 때마다 자릅니다. 점수가 임계값과 같으면 그대로 이어 붙입니다. 기본값 `0.75`는 실습용입니다. 모델과 문서에 맞춰 임계값을 정하세요.

```text
python examples/01-3_semantic.py --threshold 0.85
python examples/01-3_semantic.py --threshold 0.86
python examples/01-3_semantic.py --threshold 0.926
```

이 PDF에서는 각각 청크가 2개, 3개, 4개가 됩니다. 콘솔에서 어느 문장 사이가 잘렸는지 비교해 보세요.

### 02~06 검색

2. **BM25** · `식용유`를 `식용`, `용유`처럼 나눕니다. BM25는 질문 조각이 문서에 얼마나 자주 나오는지, 전체 문서에서 얼마나 드문지, 문서가 얼마나 긴지 반영합니다. 양수인 9개가 출력되고 `8:8`이 1위입니다.
3. **RRF** · BM25 순위 9개와 보조 함수가 구한 벡터 순위 43개를 합쳐 후보 8개를 고릅니다. 청크가 양쪽에 있으면 각각의 `1 / (60 + 순위)`를 더합니다. `—`는 BM25 순위 밖이라는 표시입니다.
4. **BGE 리랭크** · 질문과 후보 본문을 짝지어 BGE에 넣고 8개를 다시 채점합니다. `8:8`은 1위에 남고 `1:2`는 4위에서 2위로 올라갑니다. 1위 원문에서 수거장소와 전용수거함을 찾아보세요.
5. **Qdrant 벡터 검색** · Qdrant는 관계형 DB의 행에 해당하는 포인트를 저장합니다. 포인트는 ID와 벡터를 담고 payload를 더할 수 있습니다. 화요일 384차원 벡터를 담은 포인트 43개를 저장합니다. 1위는 ID `39`, 코사인 유사도 `0.860`, payload `{}`입니다.
6. **본문·문서 속성과 필터** · 포인트 `39`와 `10`에서 서로 다른 청크와 같은 `document_id=recycling.pdf`, `access_level=public`을 확인하세요. 가상 메모를 더한 컬렉션에서는 8쪽 조건에 11개, `public` 조건을 더하면 10개가 남습니다. 마지막에는 원래 컬렉션에서 `document_id`로 PDF 포인트 43개를 찾아 접근 등급을 일괄 갱신합니다.

Qdrant의 일반 벡터 검색 필터는 각 포인트의 payload를 읽습니다. 이 실습처럼 문서 속성으로 검색 범위를 좁히려면 필터에 필요한 값만 포인트마다 복제하고 바뀔 때 함께 갱신합니다. PostgreSQL과 pgvector를 쓰는 설계에서는 `documents` 한 행에 등급을 두고 `chunks.document_id`로 SQL JOIN해 현재 등급을 읽을 수 있습니다.

Qdrant 컬렉션은 메모리에 만들고 스크립트를 끝내면 사라집니다. [공식 PDF · 별표 1](https://www.law.go.kr/LSW/flDownload.do?flSeq=160907851)

- [Qdrant Python 로컬 모드](https://github.com/qdrant/qdrant-client#local-mode)
- [Qdrant · 포인트](https://qdrant.tech/documentation/manage-data/points/)
- [Qdrant · payload 갱신](https://api.qdrant.tech/api-reference/points/set-payload)
- [PostgreSQL · 테이블 JOIN](https://www.postgresql.org/docs/current/tutorial-join.html)
- [BM25 코드](https://github.com/dorianbrown/rank_bm25)
- [RRF 원 논문](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf)
- [BAAI BGE 리랭커](https://huggingface.co/BAAI/bge-reranker-v2-m3)
