"""
memory_manager.py
------------------
Handles the chatbot's "memory": storing, trimming, and formatting
conversation history so the AI can stay in context across turns.

This is the heart of Project 1 - everything the PDF calls
"Context State", "Query History", and "Sliding Window Algorithm"
lives here.
"""


class ConversationMemory:
    """
    A simple in-memory store for chat history.

    Why a CLASS instead of just a plain list in chatbot.py?
    - Keeps the trimming (sliding window) logic bundled with the data.
    - chatbot.py doesn't need to know HOW memory works, only that it
      can call .add_user_message() / .get_history(). This is
      "encapsulation" - hiding internal details behind simple methods.
    - Easy to upgrade later (e.g. swap to a database-backed class)
      without changing chatbot.py at all.
    """

    def __init__(self, max_turns: int = 10):
        """
        max_turns = how many (user + assistant) PAIRS to keep.
        Example: max_turns=10 means we keep at most 20 messages
        (10 user + 10 assistant), and drop the OLDEST pair once full.
        """
        self.max_turns = max_turns
        # Each entry looks like: {"role": "user"/"assistant", "content": "..."}
        self.history = []

    def add_user_message(self, content: str):
        """Append a user message, then check if trimming is needed."""
        self.history.append({"role": "user", "content": content})
        self._trim()

    def add_assistant_message(self, content: str):
        """Append the AI's reply, then check if trimming is needed."""
        self.history.append({"role": "assistant", "content": content})
        self._trim()

    def _trim(self):
        """
        Sliding Window / FIFO (First-In-First-Out) pruning.

        Why FIFO? The oldest messages are usually the least relevant
        to the CURRENT conversation. We keep the most recent context
        and drop what's furthest back - just like a rolling window.

        The leading underscore in _trim means "internal use only" -
        outside code (chatbot.py) should never call this directly.
        """
        max_messages = self.max_turns * 2  # 1 pair = 2 messages
        while len(self.history) > max_messages:
            self.history.pop(0)  # remove the oldest message (index 0)

    def get_history(self):
        """Return the current history list, ready to send to the API."""
        return self.history

    def clear(self):
        """Wipe memory - useful for a 'start fresh' command."""
        self.history = []

    def __len__(self):
        """Lets you write len(memory) instead of len(memory.history)."""
        return len(self.history)
