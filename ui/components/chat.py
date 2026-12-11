import streamlit as st

from components.citation_card import render_citations

HISTORY_LIMIT = 10


def queue_prompt(text: str) -> None:
    """Button callback: send this text as the next user message."""
    st.session_state.pending = text


def history_for_api(messages: list[dict]) -> list[dict]:
    turns = [{"role": m["role"], "content": m["content"]} for m in messages if not m.get("error")]
    return turns[-HISTORY_LIMIT:]


def render_response(resp: dict, idx: int, is_last: bool) -> None:
    kind = resp["type"]

    if kind == "out_of_scope":
        st.warning(resp["message"], icon="🚫")
    elif kind == "not_covered":
        st.error(resp["message"], icon="🔍")
        if resp.get("needs_hr"):
            st.caption("Please contact HR for a definitive answer.")
    elif kind == "clarification":
        st.info(resp["message"], icon="❓")
    else:
        if kind == "answer" and not resp.get("grounded", True):
            st.warning(
                "Unverified: no documents connected. This answer comes from the model's general knowledge.",
                icon="⚠️",
            )
        st.markdown(resp["message"])

    for assumption in resp.get("assumptions", []):
        st.caption(f"Assumption: {assumption}")
    if kind == "answer" and resp.get("confidence"):
        st.caption(f"Confidence: {resp['confidence']}")

    render_citations(resp.get("citations", []))

    options = resp.get("options", [])
    if kind == "clarification" and options:
        for col, (i, option) in zip(st.columns(len(options)), enumerate(options)):
            col.button(
                option,
                key=f"opt-{idx}-{i}",
                on_click=queue_prompt,
                args=(option,),
                disabled=not is_last,
            )


def render_history(messages: list[dict]) -> None:
    for idx, m in enumerate(messages):
        with st.chat_message(m["role"]):
            if m["role"] == "user":
                st.markdown(m["content"])
            elif m.get("error"):
                st.error(m["content"])
            else:
                render_response(m["response"], idx, is_last=(idx == len(messages) - 1))
