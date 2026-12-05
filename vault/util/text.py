"""Text helpers: excerpts, slugs and plain text."""

import html
import re

TAG = re.compile(r"<[^>]+>")
SPACES = re.compile(r"\s+")


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def plain(text: str) -> str:
    """Text without HTML tags and entities, with single spaces."""
    return SPACES.sub(" ", html.unescape(TAG.sub(" ", text))).strip()


def excerpt(text: str, length: int = 200) -> str:
    """The start of a story for lists: whole words, with ... when cut."""
    text = plain(text)
    if len(text) <= length:
        return text
    cut = text.rfind(" ", 0, length)
    return text[: cut if cut > 0 else length] + "..."


def paragraphs(body: str) -> list[str]:
    """A body's paragraphs: the lines that are not empty."""
    return [line.strip() for line in body.split("\n") if line.strip()]


def word_count(text: str) -> int:
    return len(plain(text).split())


def reading_minutes(text: str) -> int:
    """About 200 words a minute, at least 1."""
    return max(1, round(word_count(text) / 200))
