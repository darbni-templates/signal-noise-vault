"""Reads what a reader typed in the search box.

Words are searched together (an article must have them all). A word with a minus in front
(-sport) leaves out articles that have it. Stop words are ignored.
"""

from typing import NamedTuple

STOPWORDS = {"a", "an", "and", "at", "by", "for", "in", "is", "of", "on", "the", "to", "with"}
MAX_WORDS = 8


class Query(NamedTuple):
    terms: list[str]
    excluded: list[str]

    @property
    def empty(self) -> bool:
        return not self.terms


def parse(text: str) -> Query:
    terms: list[str] = []
    excluded: list[str] = []
    for raw in text.lower().split()[:MAX_WORDS]:
        if raw.startswith("-") and len(raw) > 1:
            excluded.append(raw[1:])
        elif raw not in STOPWORDS and raw not in terms:
            terms.append(raw)
    return Query(terms, excluded)
