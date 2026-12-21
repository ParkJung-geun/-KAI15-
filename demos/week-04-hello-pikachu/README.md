# 헬로 피카츄 · FastAPI 첫 서버

Python 3.11 이상을 사용합니다. API 키나 별도 DB 서버 없이 실행할 수 있습니다.

## Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

## macOS

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn main:app --reload
```

## 브라우저에서 확인

| 주소 | 기대 결과 |
| --- | --- |
| [127.0.0.1:8000/](http://127.0.0.1:8000/) | `{"message":"헬로 월드!"}` |
| [127.0.0.1:8000/hello/피카츄](http://127.0.0.1:8000/hello/피카츄) | `{"message":"헬로 피카츄!"}` |
| [127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | `GET /hello/{name}`에서 **Try it out → 이름 입력 → Execute** |
| [127.0.0.1:8000/health](http://127.0.0.1:8000/health) | `{"status":"ok"}` |

## Vercel에 배포

1. `main.py`와 `requirements.txt`가 있는 폴더를 GitHub 저장소에 올립니다.
2. Vercel에서 GitHub 저장소를 가져옵니다. 모노레포라면 Root Directory를 `demos/week-04-hello-pikachu`로 지정합니다. FastAPI 프레임워크로 배포합니다.
3. 배포 주소 뒤에 `/health`와 `/hello/피카츄`를 붙여 확인합니다. 다른 기기에서도 같은 공개 주소에 접속해 봅니다.
4. `main.py`의 인사말을 바꿔 push한 뒤, 배포가 준비되면 공개 주소에서 변경을 확인합니다.

`localhost`는 주소를 연 기기 자신을 뜻합니다. 휴대폰에서는 내 컴퓨터의 로컬 주소 대신 배포 URL을 엽니다.

[FastAPI 첫 단계](https://fastapi.tiangolo.com/tutorial/first-steps/) · [Vercel FastAPI 가이드](https://vercel.com/docs/frameworks/backend/fastapi)

## 추가 실습 · 포켓몬 도감 조회·등록·수정·삭제

같은 가상환경에서 `python -m uvicorn pokedex:app --port 8001`을 실행하고 [로컬 API 문서](http://127.0.0.1:8001/docs)를 엽니다. 가상환경을 활성화하지 않았다면 위 설치 절의 가상환경 Python 경로를 사용하세요.

1. `GET /pokemon`을 실행합니다. **200**과 피카츄·라이추·파이리·꼬부기가 표시됩니다.
2. `POST /pokemon`에 `{"name":"이상해씨"}`를 보냅니다. **201**과 새 항목이 표시됩니다.
3. `GET /pokemon`을 다시 실행해 다섯 항목을 확인합니다.
4. `PUT /pokemon/{pokemon_id}`에서 ID를 `4`로 지정하고 `{"name":"리자드"}`를 보냅니다. **200**과 수정된 항목이 표시됩니다.
5. `GET /pokemon?name=라이추`를 호출합니다. 쿼리 문자열 `name=라이추`를 읽어 라이추만 반환합니다. 이름을 빼면 전체 목록이 나옵니다.
6. `DELETE /pokemon/{pokemon_id}`에 꼬부기의 ID인 `2`를 넣습니다. **204**는 삭제가 끝났고 응답 본문이 없다는 뜻입니다. GET으로 다시 읽으면 그 ID의 항목이 목록에서 사라집니다.
7. POST 본문에 `{}`를 보내면 이름이 빠져 **422**입니다. 없는 주소 `/pokemons`를 열면 **404**입니다.

도감은 pokedex.py 옆의 SQLite 파일 `pokedex.db`에 저장됩니다. 처음 실행하면 기본 포켓몬 네 마리를 넣습니다. 서버를 재시작해도 등록·수정·삭제 결과가 남습니다. JSON은 API 요청과 응답에 사용하는 형식입니다.

[HTTP Cats 200](https://http.cat/200) · [201](https://http.cat/201) · [404](https://http.cat/404) · [422](https://http.cat/422)
