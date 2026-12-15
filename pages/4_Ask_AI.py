"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Ask AI", page_icon="✨", layout="wide")
require_login()


def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None


# Header & Provider Badge
st.title("✨ Ask AI About Your Earthquake Data")
st.caption(f"Powered by **{AI_PROVIDER}** · Ask natural-language questions, spot trends, or summarize records.")

api_key = find_api_key()
if not api_key:
    with st.container(border=True):
        st.warning("🔑 **API Key Required**")
        st.markdown(
            "1. Get a free key at [https://groq.com](https://groq.com) (or use an OpenAI key).\n"
            "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
            "3. Paste `AI_API_KEY = \"your-key\"` inside it and restart the app."
        )
    st.stop()

conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# ------------------------------------------------------------------
# SIDEBAR CONTROLS & DATASET SNAPSHOT
# ------------------------------------------------------------------
with st.sidebar:
    st.header("🤖 Assistant Controls")
    st.success(f"Connected to **{AI_PROVIDER}**")
    st.metric("Records in Context", f"{len(df):,}")

    if st.session_state.get("chat"):
        if st.button("🗑️ Clear Conversation", use_container_width=True):
            st.session_state["chat"] = []
            st.rerun()

    with st.expander("📋 Available Columns"):
        st.write(", ".join(f"`{col}`" for col in df.columns))

# ------------------------------------------------------------------
# TOP DATASET SUMMARY STRIP
# ------------------------------------------------------------------
with st.container(border=True):
    c1, c2, c3 = st.columns(3)
    c1.metric("Dataset Rows", f"{len(df):,}")
    if "mag" in df.columns and not df["mag"].dropna().empty:
        c2.metric("Average Magnitude", f"{df['mag'].mean():.2f}")
        c3.metric("Strongest Quake", f"{df['mag'].max():.2f}")
    else:
        c2.metric("Total Columns", len(df.columns))
        c3.metric("Status", "Ready")

# ------------------------------------------------------------------
# CHAT STATE & STARTER PROMPT BUTTONS
# ------------------------------------------------------------------
if "chat" not in st.session_state:
    st.session_state["chat"] = []

selected_prompt = None

if not st.session_state["chat"]:
    st.markdown("#### 💡 Try asking one of these:")
    p1, p2, p3 = st.columns(3)

    with p1:
        if st.button("🌍 What are the top 5 strongest earthquakes?", use_container_width=True):
            selected_prompt = "What are the top 5 strongest earthquakes in the dataset, including their location and magnitude?"
    with p2:
        if st.button("📊 Summarize the overall magnitude trends", use_container_width=True):
            selected_prompt = "Give me a concise summary of the magnitude distribution, average, and key patterns in this dataset."
    with p3:
        if st.button("📍 Which regions have the most activity?", use_container_width=True):
            selected_prompt = "Which places or regions appear most frequently in this earthquake dataset?"

# Render existing chat history with custom avatars
for message in st.session_state["chat"]:
    avatar = "🧑‍💻" if message["role"] == "user" else "✨"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# Accept either a clicked starter button OR typed chat input
typed_question = st.chat_input("Ask a question about the earthquake data...")
question = selected_prompt or typed_question

if question:
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="✨"):
        with st.spinner("Analyzing earthquake records..."):
            answer = ask_ai(question, df, api_key, st.session_state["chat"])
        st.markdown(answer)

    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]
    if selected_prompt:
        st.rerun()
