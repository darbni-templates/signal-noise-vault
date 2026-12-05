"""Lays out a day's stories in columns the way the old print page did."""

from vault.util import text

COLUMNS = 3
LINE_CHARS = 38  # characters per line in a print column


def lines_needed(story: dict) -> int:
    words = len(story["headline"]) // LINE_CHARS + 2
    return words + sum(len(p) // LINE_CHARS + 1 for p in text.paragraphs(story["body"]))


def columns(stories: list[dict]) -> list[list[dict]]:
    """The stories spread over COLUMNS columns, the longest first, each into the shortest
    column so far."""
    filled: list[list[dict]] = [[] for _ in range(COLUMNS)]
    heights = [0] * COLUMNS
    for story in sorted(stories, key=lines_needed, reverse=True):
        shortest = heights.index(min(heights))
        filled[shortest].append(story)
        heights[shortest] += lines_needed(story)
    return filled


def front_page(stories: list[dict]) -> dict:
    """The lead story (the longest) and the columns for the rest."""
    if not stories:
        return {"lead": None, "columns": [[] for _ in range(COLUMNS)]}
    lead = max(stories, key=lines_needed)
    rest = [story for story in stories if story is not lead]
    return {"lead": lead, "columns": columns(rest)}
