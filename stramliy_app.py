import os
import streamlit as st
from dotenv import load_dotenv
from graph_app import run_query  # make sure the function name matches your graph_app.py

# Load environment variables
load_dotenv()

# Streamlit page settings
st.set_page_config(page_title="Multi-Agent Chatbot", page_icon="🤖")

# Initialize chat history
if "msgs" not in st.session_state:
    st.session_state.msgs = []

st.title("🤖 Multi-Agent Chatbot")

# Display chat history
for role, msg in st.session_state.msgs:
    with st.chat_message(role):
        st.markdown(msg)

# Chat input
inp = st.chat_input("Type your question...")

if inp:
    # Add user message
    st.session_state.msgs.append(("user", inp))

    # Process input
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                out = run_query(inp)  # make sure run_query returns dict or string
                if isinstance(out, dict):
                    ans = out.get("output", "")
                else:
                    ans = str(out)
            except Exception as e:
                ans = f"⚠️ Error: {e}"

            st.markdown(ans)

    # Add assistant message
    st.session_state.msgs.append(("assistant", ans))
