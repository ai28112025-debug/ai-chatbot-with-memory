"""
chatbot.py
----------
Entry point. Runs a terminal chat loop that:
1. Takes user input
2. Validates it (blocks empty/whitespace input - the "Structural
   Validation Gate" from the PDF)
3. Sends full history + new message to Groq
4. Prints & stores the response
5. Repeats until the user types 'exit'

Run with:  python chatbot.py
"""

from groq import Groq
from config import GROQ_API_KEY, MODEL_NAME, SYSTEM_PROMPT, MAX_HISTORY_TURNS
from memory_manager import ConversationMemory


def get_ai_response(client: Groq, memory: ConversationMemory) -> str:
    """
    Builds the full message payload (system prompt + history) and
    sends ONE request to Groq. Returns just the reply text.

    This is the "Constructing the Artificial Memory Loop" step from
    the PDF: Input (M_t U H_t-1) -> Process -> Output (R_t)
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + memory.get_history()

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.7,   # 0 = very predictable, 1 = more creative
    )
    return response.choices[0].message.content


def main():
    # --- Step 0: Fail fast if there's no API key ---
    if not GROQ_API_KEY:
        print("Error: GROQ_API_KEY not found. Add it to your .env file.")
        return

    client = Groq(api_key=GROQ_API_KEY)
    memory = ConversationMemory(max_turns=MAX_HISTORY_TURNS)

    print("AI Chatbot with Memory")
    print("Type 'exit' to quit, 'clear' to reset memory.\n")

    while True:
        user_input = input("You: ").strip()

        # --- Structural Validation Gate ---
        # Blocks empty or whitespace-only input BEFORE it ever
        # reaches the API. Without this, Groq returns a 400 Bad
        # Request error and can crash the script.
        if not user_input:
            print("Please type something.\n")
            continue

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        if user_input.lower() == "clear":
            memory.clear()
            print("Memory cleared.\n")
            continue

        # --- Terminal Append Sequence: Step 1 (Ingest & Append) ---
        memory.add_user_message(user_input)

        try:
            # --- Terminal Append Sequence: Step 2 (Transmit & Record) ---
            reply = get_ai_response(client, memory)
            memory.add_assistant_message(reply)
            print(f"AI: {reply}\n")

        except Exception as e:
            # Catches API errors (bad key, network issue, rate limit, etc.)
            # without crashing the whole program.
            print(f"Error talking to Groq: {e}\n")


if __name__ == "__main__":
    main()
