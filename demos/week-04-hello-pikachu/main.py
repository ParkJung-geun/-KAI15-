from fastapi import FastAPI

app = FastAPI(title="헬로 피카츄")


@app.get("/")
def hello_world():
    return {"message": "헬로 월드!"}


@app.get("/hello/{name}")
def hello(name: str):
    return {"message": f"헬로 {name}!"}


@app.get("/health")
def health():
    return {"status": "ok"}
