import re

from app.models.schemas import (
    BBox,
    ChatRequest,
    ChatResponse,
    Citation,
    DocumentInfo,
)

# One sample query per response type, reused for the Swagger examples and the tests.
SAMPLE_QUERIES = {
    "answer": "How many sick leaves do I get?",
    "clarification": "I need a day off, I'm unwell",
    "chitchat": "hi",
    "out_of_scope": "write me a poem",
    "not_covered": "What is the dress code on Mars?",
}

SICK_ELIGIBILITY = Citation(
    chunk_id="leave-v3-4.2.1",
    doc_title="Leave Policy",
    doc_version="3.0",
    section_path=["Leave Policy", "Sick Leave", "Entitlement"],
    clause_id="4.2.1",
    page_start=7,
    page_end=7,
    snippet="Every permanent employee is entitled to 12 days of paid sick leave per calendar year.",
    source_path="data/policies/leave_policy.pdf",
    char_start=10234,
    char_end=10612,
    bbox=[BBox(page=7, x0=72, y0=210, x1=523, y1=290)],
)
SICK_CERTIFICATE = Citation(
    chunk_id="leave-v3-4.2.2",
    doc_title="Leave Policy",
    doc_version="3.0",
    section_path=["Leave Policy", "Sick Leave", "Medical certificate"],
    clause_id="4.2.2",
    page_start=7,
    page_end=8,
    snippet="A medical certificate is required for sick leave of more than 3 consecutive days.",
    source_path="data/policies/leave_policy.pdf",
    char_start=10613,
    char_end=10890,
    bbox=[BBox(page=7, x0=72, y0=300, x1=523, y1=350), BBox(page=8, x0=72, y0=72, x1=523, y1=100)],
)
CAB_HQ = Citation(
    chunk_id="travel-v2-3.1",
    doc_title="Travel and Expense Policy",
    doc_version="2.0",
    section_path=["Travel and Expense Policy", "Local Conveyance", "Head office"],
    clause_id="3.1",
    page_start=4,
    page_end=4,
    snippet="Head office employees may claim cab reimbursement up to Rs 500 per trip for late-night travel.",
    source_path="data/policies/travel_policy.docx",
)
CAB_FIELD = Citation(
    chunk_id="travel-v2-3.2",
    doc_title="Travel and Expense Policy",
    doc_version="2.0",
    section_path=["Travel and Expense Policy", "Local Conveyance", "Field staff"],
    clause_id="3.2",
    page_start=4,
    page_end=5,
    snippet="Field staff may claim cab reimbursement up to Rs 1,200 per day when travelling to client sites.",
    source_path="data/policies/travel_policy.docx",
)
CARRY_FORWARD = Citation(
    chunk_id="leave-v3-6.1",
    doc_title="Leave Policy",
    doc_version="3.0",
    section_path=["Leave Policy", "Carry Forward"],
    clause_id="6.1",
    page_start=11,
    page_end=11,
    snippet="Up to 10 days of earned leave can be carried forward to the next calendar year.",
    source_path="data/policies/leave_policy.pdf",
)
CASUAL_LEAVE = Citation(
    chunk_id="leave-v3-4.3.1",
    doc_title="Leave Policy",
    doc_version="3.0",
    section_path=["Leave Policy", "Casual Leave", "Entitlement"],
    clause_id="4.3.1",
    page_start=8,
    page_end=8,
    snippet="Every employee is entitled to 8 days of casual leave per calendar year, up to 2 days at a time.",
    source_path="data/policies/leave_policy.pdf",
)
WFH_POLICY = Citation(
    chunk_id="wfh-v1-2.1",
    doc_title="Work From Home Policy",
    doc_version="1.0",
    section_path=["Work From Home Policy", "Eligibility"],
    clause_id="2.1",
    page_start=2,
    page_end=2,
    snippet="Eligible employees may work from home up to 2 days per week with manager approval.",
    source_path="data/policies/wfh_policy.pdf",
)
NOTICE_CURRENT = Citation(
    chunk_id="hr-v4-9.1",
    doc_title="Employee Handbook",
    doc_version="4.0",
    section_path=["Employee Handbook", "Separation", "Notice period"],
    clause_id="9.1",
    page_start=22,
    page_end=22,
    snippet="The notice period for confirmed employees is 60 days.",
    source_path="data/policies/employee_handbook.pdf",
)
NOTICE_OLD = Citation(
    chunk_id="hr-v3-9.1",
    doc_title="Employee Handbook",
    doc_version="3.0",
    section_path=["Employee Handbook", "Separation", "Notice period"],
    clause_id="9.1",
    page_start=20,
    page_end=20,
    snippet="The notice period for confirmed employees is 30 days.",
    source_path="data/policies/employee_handbook_v3.pdf",
    is_current=False,
)
PROBATION_INFERRED = Citation(
    chunk_id="hr-v4-9.3",
    doc_title="Employee Handbook",
    doc_version="4.0",
    section_path=["Employee Handbook", "Separation", "Probation"],
    clause_id="9.3",
    page_start=23,
    page_end=23,
    snippet="During probation, the notice period is 15 days.",
    source_path="data/policies/employee_handbook.pdf",
    heading_inferred=True,
)

DOCUMENTS = [
    DocumentInfo(
        doc_id="leave_policy",
        title="Leave Policy",
        version="3.0",
        effective_date="2026-01-01",
        is_current=True,
        source_path="data/policies/leave_policy.pdf",
    ),
    DocumentInfo(
        doc_id="travel_policy",
        title="Travel and Expense Policy",
        version="2.0",
        effective_date="2025-07-01",
        is_current=True,
        source_path="data/policies/travel_policy.docx",
    ),
    DocumentInfo(
        doc_id="employee_handbook",
        title="Employee Handbook",
        version="4.0",
        effective_date="2026-04-01",
        is_current=True,
        source_path="data/policies/employee_handbook.pdf",
    ),
]


def _has(pattern: str, text: str) -> bool:
    return re.search(pattern, text, re.IGNORECASE) is not None


def reply(req: ChatRequest) -> ChatResponse:
    q = req.query
    loc = req.profile.location

    # Use case 5: missing slot (location unknown)
    if _has(r"\bcarry\s*forward\b", q):
        if not loc:
            return ChatResponse(
                type="clarification",
                message="Carry-forward rules depend on your work location. Where do you work?",
                options=["Head office", "Field / branch"],
            )
        return ChatResponse(
            type="answer",
            message=f"For {loc}, up to 10 days of earned leave can be carried forward to the next year.",
            citations=[CARRY_FORWARD],
            confidence="high",
        )

    # Use case 2: ambiguous request
    if _has(r"\bday off\b|\bunwell\b", q):
        return ChatResponse(
            type="clarification",
            message="Which kind of leave do you want to know about?",
            options=["Sick leave", "Casual leave", "Work from home"],
        )

    # Use case 3: personalization (answer depends on profile.location)
    if _has(r"\bcab\b", q):
        is_field = bool(loc and _has(r"field|branch", loc))
        assumptions = [] if loc else ["No location set, assuming head office."]
        return ChatResponse(
            type="answer",
            message=(
                "As field staff, you can claim up to Rs 1,200 per day for cab travel to client sites. "
                "Head office staff are limited to Rs 500 per trip."
                if is_field
                else "At head office, you can claim up to Rs 500 per trip for late-night cab travel. "
                "Field staff can claim up to Rs 1,200 per day."
            ),
            citations=[CAB_FIELD, CAB_HQ] if is_field else [CAB_HQ, CAB_FIELD],
            assumptions=assumptions,
            confidence="high" if loc else "medium",
        )

    # Use case 7: superseded version flagged, current one preferred
    if _has(r"\bnotice period\b|\bprobation\b", q):
        return ChatResponse(
            type="answer",
            message=(
                "The current notice period for confirmed employees is 60 days (Handbook v4.0). "
                "An older version (v3.0) said 30 days and is superseded. During probation it is 15 days."
            ),
            citations=[NOTICE_CURRENT, NOTICE_OLD, PROBATION_INFERRED],
            assumptions=["Older version shown for comparison only."],
            confidence="medium",
        )

    # Use cases 1 and 4: direct answer and follow-up
    if _has(r"\bsick\b|\bmore than \d+ days\b", q):
        return ChatResponse(
            type="answer",
            message=(
                "You get 12 days of paid sick leave per calendar year. "
                "A medical certificate is required if you are away for more than 3 consecutive days."
            ),
            citations=[SICK_ELIGIBILITY, SICK_CERTIFICATE],
            confidence="high",
        )

    if _has(r"\bcasual\b", q):
        return ChatResponse(
            type="answer",
            message="You get 8 days of casual leave per calendar year, up to 2 days at a time.",
            citations=[CASUAL_LEAVE],
            confidence="high",
        )
    if _has(r"\bwork from home\b|\bwfh\b", q):
        return ChatResponse(
            type="answer",
            message="Eligible employees may work from home up to 2 days per week with manager approval.",
            citations=[WFH_POLICY],
            confidence="high",
        )
    if _has(r"^\s*(head office|field\s*/\s*branch)\s*$", q):
        return ChatResponse(
            type="answer",
            message=f"For {q.strip()} employees, up to 10 days of earned leave can be carried forward to the next year.",
            citations=[CARRY_FORWARD],
            confidence="high",
        )

    # Use case 8: chit-chat (checked after policy topics, so mixed messages are policy questions)
    if _has(r"\b(hi|hello|hey|thanks|thank you)\b|how are you", q):
        return ChatResponse(
            type="chitchat",
            message="Hello! I'm the HR policy assistant. Ask me anything about leave, travel or the handbook.",
        )

    if _has(r"\b(poem|joke|story|recipe)\b", q):
        return ChatResponse(
            type="out_of_scope",
            message="I can only help with HR policy questions, such as leave, travel expenses or notice periods.",
        )

    # Use case 6: not covered
    return ChatResponse(
        type="not_covered",
        message="I could not find this in the HR policy documents. Please contact HR for help.",
        needs_hr=True,
    )
