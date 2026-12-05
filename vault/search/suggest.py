"""Did you mean: when a search finds nothing, the indexed word closest to what was typed."""

MAX_DISTANCE = 2


def distance(a: str, b: str, limit: int = MAX_DISTANCE) -> int:
    """The edit distance of two words, or limit + 1 once it is clearly larger."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a, start=1):
        current = [i]
        for j, char_b in enumerate(b, start=1):
            cost = 0 if char_a == char_b else 1
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost))
        if min(current) > limit:
            return limit + 1
        previous = current
    return previous[-1]


def did_you_mean(conn, word: str) -> str | None:
    """The closest indexed word that starts with the same letter, the most common on a tie."""
    if len(word) < 4:
        return None
    rows = conn.execute(
        "SELECT term, SUM(tf) AS uses FROM terms WHERE term LIKE ? GROUP BY term",
        (word[0] + "%",),
    ).fetchall()
    best = None
    for term, uses in rows:
        gap = distance(word, term)
        if gap == 0:
            return None  # the word is in the index: nothing to suggest
        if gap <= MAX_DISTANCE and (best is None or (gap, -uses, term) < best):
            best = (gap, -uses, term)
    return best[2] if best else None
