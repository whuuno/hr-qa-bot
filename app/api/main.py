from fastapi import FastAPI, HTTPException

from app.api import fake
from app.models.schemas import ChatRequest, ChatResponse, DocumentInfo

app = FastAPI(title="HR Policy Assistant")

# One example per response type, shown in Swagger (/docs). Built from the fake replies so they never drift.
_CHAT_EXAMPLES = {
    t: {"summary": t, "value": fake.reply(ChatRequest(query=q)).model_dump()}
    for t, q in fake.SAMPLE_QUERIES.items()
}


@app.get("/health")
def health():
    return {"status": "ok"}

@app.post(
    "/chat",
    response_model=ChatResponse,
    responses={200: {"content": {"application/json": {"examples": _CHAT_EXAMPLES}}}},
)
def chat(req: ChatRequest) -> ChatResponse:
    return fake.reply(req)


@app.get("/documents", response_model=list[DocumentInfo])
def documents():
    return fake.DOCUMENTS


@app.post("/ingest", status_code=501)
def ingest():
    raise HTTPException(status_code=501, detail="Ingestion is not implemented yet (Phase 4).")