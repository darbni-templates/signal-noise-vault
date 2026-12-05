"""How the archive splits text into words for the search index (search/indexer.py).

A word is lower case, without the punctuation around it ("Sitra." -> "sitra", "(budget)" ->
"budget"), and without a trailing 's ("Bahrain's" -> "bahrain"). Stop words are left out.
"""

import string

PUNCTUATION = string.punctuation + "“”‘’"  # with curly quotes
STOPWORDS = {"a", "an", "and", "at", "by", "for", "in", "is", "of", "on", "the", "to", "with"}


def clean_word(raw: str) -> str:
    """One word as the index keeps it, or "" if nothing is left."""
    word = raw.lower().strip(PUNCTUATION)
    if word.endswith("'s"):
        word = word[:-2]
    return word


def words(text: str) -> list[str]:
    """The words of a text, in order, as the index keeps them."""
    found = []
    for raw in text.split():
        word = clean_word(raw)
        if word and word not in STOPWORDS:
            found.append(word)
    return found


def counts(text: str) -> dict[str, int]:
    """How often each word is in the text."""
    found: dict[str, int] = {}
    for word in words(text):
        found[word] = found.get(word, 0) + 1
    return found
