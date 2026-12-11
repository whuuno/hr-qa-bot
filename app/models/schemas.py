from typing import Literal

from pydantic import BaseModel, Field

ResponseType = Literal["answer", "clarification", "chitchat", "out_of_scope", "not_covered"]
Confidence = Literal["low", "medium", "high"]


class Profile(BaseModel):
    role: str | None = None
    location: str | None = None
    department: str | None = None
    employment_type: str | None = None
    grade: str | None = None


class HistoryTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    query: str = Field(min_length=1)
    history: list[HistoryTurn] = Field(default_factory=list)
    profile: Profile = Field(default_factory=Profile)


class BBox(BaseModel):
    page: int
    x0: float
    y0: float
    x1: float
    y1: float


class Citation(BaseModel):
    chunk_id: str
    doc_title: str
    doc_version: str
    section_path: list[str]
    clause_id: str | None = None
    page_start: int | None = None
    page_end: int | None = None
    snippet: str
    source_path: str
    # optional, best effort
    char_start: int | None = None
    char_end: int | None = None
    bbox: list[BBox] | None = None
    # trust flags
    is_current: bool = True
    heading_inferred: bool = False


class ChatResponse(BaseModel):
    type: ResponseType
    message: str
    citations: list[Citation] = Field(default_factory=list)
    options: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    confidence: Confidence | None = None
    grounded: bool = True
    needs_hr: bool = False


class DocumentInfo(BaseModel):
    doc_id: str
    title: str
    version: str
    effective_date: str
    is_current: bool
    source_path: str
