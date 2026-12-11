import streamlit as st

import api_client
from components.chat import queue_prompt

NOT_SET = "(not set)"

PROFILE_OPTIONS = {
    "role": ["Employee", "Manager", "Field Sales Exec", "HR"],
    "location": ["Head office", "Field staff"],
    "department": ["Engineering", "Sales", "Finance", "HR"],
    "employment_type": ["Permanent", "Contract", "Intern"],
}

# One example per README use case
EXAMPLES = [
    ("1. Direct answer", "How many sick leaves do I get?"),
    ("2. Ambiguous request", "I need a day off, I'm unwell"),
    ("3. Depends on profile", "What's the cab reimbursement limit?"),
    ("4. Follow-up", "And what if it's more than 3 days?"),
    ("5. Missing location", "Can I carry forward leaves?"),
    ("6. Not covered", "What is the dress code on Mars?"),
    ("7. Superseded version", "What is the notice period?"),
    ("8a. Chit-chat", "hi"),
    ("8b. Out of scope", "write me a poem"),
]


def _clear_chat() -> None:
    st.session_state.messages = []


def render_sidebar() -> dict:
    """Draw the sidebar and return the profile dict to send with each request."""
    with st.sidebar:
        st.header("Your profile")
        profile = {}
        for key, choices in PROFILE_OPTIONS.items():
            value = st.selectbox(key.replace("_", " ").title(), [NOT_SET, *choices], key=f"profile_{key}")
            profile[key] = None if value == NOT_SET else value

        st.divider()
        st.subheader("Try these")
        for i, (label, query) in enumerate(EXAMPLES):
            st.button(label, key=f"example-{i}", on_click=queue_prompt, args=(query,), width="stretch")

        st.divider()
        st.button("Clear chat", on_click=_clear_chat, width="stretch")
        if api_client.is_healthy():
            st.success("API connected", icon="✅")
        else:
            st.error("API not reachable", icon="🔌")
    return profile
