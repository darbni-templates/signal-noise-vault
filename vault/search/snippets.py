"""The short piece of an article shown under each search result."""

LEAD = 30  # characters shown before the first searched word


def make(body: str, terms: list[str], width: int = 160) -> str:
    """About `width` characters of the body around the first searched word, with ... where the
    body goes on."""
    text = body.replace("\n", " ")
    lower = text.lower()
    start = 0
    for term in terms:
        found = lower.find(term)
        if found != -1:
            start = max(0, found - LEAD)
            break
    piece = text[start : start + width]
    before = "..." if start > 0 else ""
    after = "..." if start + width < len(text) else ""
    return f"{before}{piece}{after}"
