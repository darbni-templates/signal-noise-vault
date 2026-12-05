"""Marks the searched words in a snippet with <mark>, for the results page and the API."""

from markupsafe import escape


def spots(text: str, terms: list[str]) -> list[tuple[int, int]]:
    """(start, length) of every searched word in the text, from left to right."""
    found = []
    clean = " ".join(text.split()).lower()  # compare without the extra spaces
    for term in terms:
        start = clean.find(term)
        while start != -1:
            found.append((start, len(term)))
            start = clean.find(term, start + len(term))
    return sorted(found)


def mark(snippet: str, terms: list[str]) -> str:
    """The snippet as HTML, each searched word inside <mark></mark>."""
    out = str(escape(snippet))
    for start, length in reversed(spots(snippet, terms)):
        out = out[:start] + "<mark>" + out[start : start + length] + "</mark>" + out[start + length :]
    return out
