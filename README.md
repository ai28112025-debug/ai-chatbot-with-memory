# AI Chatbot with Memory (Project 1 - Stateful Architecture)

A terminal-based chatbot that remembers previous messages within a
live session, built on top of a **stateless** LLM API (Groq).

## Why this project matters

LLM APIs don't remember anything by default — every request is
treated as a brand new, isolated conversation. This project builds
the memory layer manually: an in-memory list that stores every
turn, gets resent with each new request, and gets trimmed (sliding
window) once it grows too large.

## Architecture

```
User Input -> Validation Gate -> Memory (append) -> Groq API (full history)
           -> Memory (append reply) -> Print to terminal
```

| File | Responsibility |
|---|---|
| `config.py` | Settings: API key, model name, memory size, system prompt |
| `memory_manager.py` | `ConversationMemory` class: stores + trims chat history |
| `chatbot.py` | Main loop: input validation, calls Groq, prints replies |

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Get a **free** Groq API key: https://console.groq.com/keys
3. Copy `.env.example` to `.env` and paste your key:
   ```
   cp .env.example .env
   ```
4. Run the console version:
   ```
   python chatbot.py
   ```
5. Or run the Streamlit web version:
   ```
   streamlit run app.py
   ```

## How memory works (Sliding Window)

- Every user message + AI reply is stored as a pair.
- `MAX_HISTORY_TURNS` (default 10) caps how many pairs are kept.
- Once the limit is crossed, the **oldest** pair is dropped first
  (FIFO — First In, First Out). This keeps the conversation payload
  from growing forever and blowing past the model's token limit.

## Testing memory (the "Memory Exam")

```
You: My name is Anie
AI: Nice to meet you, Anie!
You: Write a short poem about the ocean
AI: (long poem...)
You: What is my name?
AI: Your name is Anie.
```

If the last answer is correct, memory is working.

## Commands

- `exit` — quit the chatbot
- `clear` — wipe conversation memory and start fresh

## Possible upgrades

- Swap terminal input for a Streamlit UI
- Persist memory to a database (SQLite/PostgreSQL) instead of RAM
- Summarize old messages instead of deleting them, to preserve more context
- Add token counting instead of just counting message pairs