"""
app.py
------
Streamlit web UI for the same chatbot logic in chatbot.py.

Key idea: memory_manager.py and config.py are reused UNCHANGED.
Only the input/output layer is different - this is what "separation
of concerns" buys you in practice.

Run with:  streamlit run app.py
"""

import streamlit as st
from groq import Groq
from config import GROQ_API_KEY, MODEL_NAME, SYSTEM_PROMPT, MAX_HISTORY_TURNS
from memory_manager import ConversationMemory

# --- Page setup (must be the first Streamlit command) ---
st.set_page_config(page_title="AI Chatbot with Memory", page_icon="🤖")
st.title("🤖 AI Chatbot with Memory")


# --- Step 1: Initialize memory ONCE per session ---
# Streamlit re-runs this whole script top-to-bottom on every user action.
# Without session_state, `memory` would reset to empty every single time
# you sent a message - which would defeat the entire point of this project.
# `st.session_state` is a dict that persists across reruns for the same
# browser session.
if "memory" not in st.session_state:
    st.session_state.memory = ConversationMemory(max_turns=MAX_HISTORY_TURNS)

if "client" not in st.session_state:
    if not GROQ_API_KEY:
        st.error("GROQ_API_KEY not found. Add it to your .env file.")
        st.stop()  # halts execution here, like `return` in chatbot.py
    st.session_state.client = Groq(api_key=GROQ_API_KEY)

memory = st.session_state.memory
client = st.session_state.client


# --- Step 2: Sidebar controls ---
with st.sidebar:
    st.subheader("Session Info")
    st.write(f"Messages in memory: {len(memory)}")
    st.write(f"Max pairs kept: {MAX_HISTORY_TURNS}")

    if st.button("Clear memory"):
        memory.clear()
        st.rerun()  # re-run the script so the chat display refreshes empty


# --- Step 3: Render existing chat history on screen ---
# On every rerun, we redraw the WHOLE conversation from memory.history,
# since Streamlit doesn't remember what was drawn last time - only the
# data in session_state survives.
for msg in memory.get_history():
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# --- Step 4: Handle new input ---
# st.chat_input renders a chat box pinned to the bottom of the page.
# It returns None until the user actually submits something.
user_input = st.chat_input("Type your message...")

if user_input:
    # --- Structural Validation Gate ---
    # st.chat_input already blocks pure whitespace/empty submits on its
    # own, but we keep an explicit check - never trust the UI alone.
    if not user_input.strip():
        st.warning("Please type something.")
        st.stop()

    # Show the user's message immediately
    with st.chat_message("user"):
        st.markdown(user_input)

    # --- Terminal Append Sequence: Step 1 (Ingest & Append) ---
    memory.add_user_message(user_input)

    # --- Terminal Append Sequence: Step 2 (Transmit & Record) ---
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                messages = [{"role": "system", "content": SYSTEM_PROMPT}] + memory.get_history()
                response = client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=messages,
                    temperature=0.7,
                )
                reply = response.choices[0].message.content
                st.markdown(reply)
                memory.add_assistant_message(reply)
            except Exception as e:
                st.error(f"Error talking to Groq: {e}")
