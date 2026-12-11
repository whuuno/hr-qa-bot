import streamlit as st

import api_client
from components.chat import history_for_api, render_history
from components.sidebar import render_sidebar

st.set_page_config(page_title="HR Policy Assistant", page_icon="💬")
st.title("HR Policy Assistant")
st.caption("Ask about leave, travel and other HR policies. Answers cite the source clause.")

st.session_state.setdefault("messages", [])
st.session_state.setdefault("pending", None)

profile = render_sidebar()
render_history(st.session_state.messages)

prompt = st.chat_input("Ask an HR policy question")
if st.session_state.pending:  # set by an option or example button
    prompt, st.session_state.pending = st.session_state.pending, None

if prompt:
    history = history_for_api(st.session_state.messages)  # before adding this question
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                resp = api_client.send_chat(prompt, history, profile)
                reply = {"role": "assistant", "content": resp["message"], "response": resp}
            except api_client.ApiError as e:
                reply = {"role": "assistant", "content": str(e), "error": True}
    st.session_state.messages.append(reply)
    st.rerun()
