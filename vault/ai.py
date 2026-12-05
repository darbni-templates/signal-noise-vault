"""The one place the site talks to an AI model.

Always call it as:

    from vault import ai
    reply = ai.ask_llm(prompt)

Not `from vault.ai import ask_llm`: Darbni's tests swap ai.ask_llm for a fake model, and that
import would keep this real one. No model is connected, so ask_llm raises at once, like a model
that is down: every feature that uses AI needs a fallback.
"""


def ask_llm(prompt: str) -> str:
    raise RuntimeError("No AI model is connected (vault/ai.py).")
