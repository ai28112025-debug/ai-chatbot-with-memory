"""
config.py
---------
Central place for all settings. Change values here instead of
hunting through chatbot.py. This is a common best practice called
"separation of configuration from logic".
"""
def main():
    print(f"[DEBUG] MAX_HISTORY_TURNS = {MAX_HISTORY_TURNS}")   # add this line
    if not GROQ_API_KEY:
        ...
import os
from dotenv import load_dotenv

load_dotenv()  # Reads the .env file and loads variables into the environment

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Free, fast Groq model. You can swap this for any other Groq-hosted model.
MODEL_NAME = "llama-3.3-70b-versatile"

# How many (user + assistant) PAIRS to remember.
# 10 pairs = 20 messages max kept in memory at once.
MAX_HISTORY_TURNS = 10

SYSTEM_PROMPT = (
    "You are a helpful, friendly AI assistant. "
    "Keep answers clear and concise."
)
