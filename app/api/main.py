from fastapi import FastAPI

app = FastAPI(title="HR Policy Assistant")


@app.get("/health")
def health():
    return {"status": "ok"}