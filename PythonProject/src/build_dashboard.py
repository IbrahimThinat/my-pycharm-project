"""
build_dashboard.py
---------------------------------------------------------------------
Streamlit Web UI for Insight Bot
"""

import sys
from pathlib import Path
import streamlit as st

# Ensure src/ directory is in Python path for imports
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))

from agent_full import ask_insight_bot

# Page Configuration
st.set_page_config(
    page_title="Insight Bot Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Insight Bot — Retail Data Analytics")
st.caption("Ask questions about retail store sales, run automated Python data queries, and generate visual charts.")

# Initialize Chat Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Existing Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "image_artifact" in msg and msg["image_artifact"]:
            st.image(msg["image_artifact"], caption="Generated Chart")

# Chat Input Box
if user_query := st.chat_input("Ask a question about sales, categories, or trends..."):
    # Render user query
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    # Generate assistant response
    with st.chat_message("assistant"):
        with st.spinner("Insight Bot is analyzing your data..."):
            try:
                result = ask_insight_bot(user_query)
                answer_text = result.get("answer", "No answer returned.")
                image_artifact = result.get("image_artifact")

                st.markdown(answer_text)

                if image_artifact and Path(image_artifact).exists():
                    st.image(image_artifact, caption="Generated Visual Chart")

                # Store assistant output in session
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer_text,
                    "image_artifact": image_artifact
                })

            except Exception as e:
                error_msg = f"An error occurred while processing your request: `{e}`"
                st.error(error_msg)