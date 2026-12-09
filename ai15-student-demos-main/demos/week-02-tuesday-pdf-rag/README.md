# PDF에서 근거 찾기

**“튀김하고 남은 식용유는 어디에 버려요?”**를 한 질문으로 실습합니다. [입문 실습 실행 명령](examples/README.md)

## 준비

Python 3.13과 Node.js 24를 사용합니다. 이 폴더에서 실행하세요.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
curl.exe -fL 'https://www.law.go.kr/LSW/flDownload.do?flSeq=160907851' -o recycling.pdf
Get-FileHash recycling.pdf -Algorithm SHA256
```

PDF 해시 `BF8ABF8D73F566D7E01AA3C4100EE8D5434E6F02F082B3B44AC96125BB4D57B2`. 기후에너지환경부훈령 제18호 별표 1을 사용합니다. [공식 PDF](https://www.law.go.kr/LSW/flDownload.do?flSeq=160907851)

첫 임베딩·리랭크 실행은 모델을 `.models/`에 내려받으므로 수업 전에 준비하면 됩니다. 입문 실습에는 API 키가 필요 없습니다.

`e5`는 검색에 쓸 벡터를 만들고, `bge`는 질문과 후보의 관련성을 채점합니다. 각 `.json`은 글을 토큰 번호로 바꾸는 데, `.onnx`는 모델을 실행하는 데 씁니다.

## 입문 실습

**임베딩 소개 → 청크·임베딩 → DB 저장 → 벡터 검색 → 상위 k개 원문 확인 → 답변 점검.** 01~03은 교육생 실습, 05는 강사 시연입니다. [파일별 명령과 출력](examples/README.md)

## 심화 예제

- [혼합 검색과 재검색을 포함한 이전 실습 기록](https://github.com/DevYeop/ai15-student-demos/tree/54c7aa5/demos/week-02-tuesday-pdf-rag/examples)
- [기존 전체 실습 설명과 14문항 검색 조사](https://github.com/DevYeop/ai15-student-demos/blob/9de53d4/demos/week-02-tuesday-pdf-rag/README.md)
