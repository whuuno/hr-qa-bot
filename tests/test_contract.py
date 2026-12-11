import pytest
from fastapi.testclient import TestClient

from app.api.fake import SAMPLE_QUERIES
from app.api.main import app
from app.models.schemas import ChatResponse, Citation

client = TestClient(app)


def chat(query: str, **profile) -> ChatResponse:
    r = client.post("/chat", json={"query": query, "profile": profile})
    assert r.status_code == 200
    return ChatResponse.model_validate(r.json())  # response must match the contract


@pytest.mark.parametrize("expected_type, query", SAMPLE_QUERIES.items())
def test_one_query_per_response_type(expected_type, query):
    assert chat(query).type == expected_type


@pytest.mark.parametrize("option", ["Sick leave", "Casual leave", "Work from home", "Head office", "Field / branch"])
def test_clarification_options_lead_to_answers(option):
    res = chat(option)
    assert res.type == "answer" and len(res.citations) >= 1


def test_answer_has_two_fully_populated_citations():
    res = chat("How many sick leaves do I get?")
    assert len(res.citations) == 2
    for c in res.citations:
        Citation.model_validate(c.model_dump())
        assert c.doc_title and c.doc_version and c.section_path and c.clause_id
        assert c.page_start and c.page_end and c.snippet and c.source_path
    assert res.confidence == "high"


def test_clarification_has_options():
    res = chat("I need a day off, I'm unwell")
    assert res.options == ["Sick leave", "Casual leave", "Work from home"]
    assert res.citations == []


def test_non_answer_types_have_no_citations():
    for t in ("chitchat", "out_of_scope", "not_covered"):
        assert chat(SAMPLE_QUERIES[t]).citations == []


def test_not_covered_points_to_hr():
    assert chat(SAMPLE_QUERIES["not_covered"]).needs_hr is True


def test_mixed_greeting_is_a_policy_answer():
    assert chat("hi, how many sick leaves do I get?").type == "answer"


def test_hi_does_not_match_inside_words():
    assert chat("which policy applies to me?").type == "not_covered"


def test_personalization_changes_the_answer():
    hq = chat("What is the cab reimbursement limit?", location="Head office")
    field = chat("What is the cab reimbursement limit?", location="Field staff")
    assert hq.citations[0].clause_id == "3.1"
    assert field.citations[0].clause_id == "3.2"
    assert hq.message != field.message


def test_missing_location_triggers_clarification():
    assert chat("Can I carry forward leaves?").type == "clarification"
    assert chat("Can I carry forward leaves?", location="Pune").type == "answer"


def test_superseded_and_inferred_flags():
    res = chat("What is the notice period?")
    assert any(not c.is_current for c in res.citations)
    assert any(c.heading_inferred for c in res.citations)


def test_empty_query_is_rejected():
    assert client.post("/chat", json={"query": ""}).status_code == 422
    assert client.post("/chat", json={}).status_code == 422


def test_documents_stub():
    r = client.get("/documents")
    assert r.status_code == 200 and len(r.json()) >= 1


def test_ingest_not_implemented():
    assert client.post("/ingest").status_code == 501


def test_health():
    assert client.get("/health").json() == {"status": "ok"}