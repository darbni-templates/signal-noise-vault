"""The search behind /api/search, for our news partners.

Written in 2022 for the partner API before the index existed, and kept because partners rely on
its results. It reads every article and counts the words itself.
"""

from vault.search import highlight, query_parser, snippets, tokenize


def load_all(conn) -> list[dict]:
    rows = conn.execute(
        "SELECT id, headline, body, published_at, section_id, author_id, status, embargo_until"
        " FROM articles"
    ).fetchall()
    return [dict(row) for row in rows]


def score(article: dict, terms: list[str], excluded: list[str]) -> int | None:
    """How often the terms are in the article, or None if it doesn't match."""
    found = tokenize.counts(f"{article['headline']} {article['body']}")
    if any(term not in found for term in terms):
        return None
    if any(word in found for word in excluded):
        return None
    return sum(found[term] for term in terms)


def search(conn, text: str) -> list[dict]:
    """Every matching article, best first, with its score."""
    query = query_parser.parse(text)
    if query.empty:
        return []
    results = []
    for article in load_all(conn):
        points = score(article, query.terms, query.excluded)
        if points is not None:
            results.append({**article, "score": points})
    # Best score first, then the newest, then the higher id.
    results.sort(key=lambda a: (a["score"], a["published_at"], a["id"]), reverse=True)
    return results


def as_json(article: dict, terms: list[str], width: int) -> dict:
    piece = snippets.make(article["body"], terms, width)
    return {
        "id": article["id"],
        "headline": article["headline"],
        "snippet": piece,
        "highlighted": highlight.mark(piece, terms),
    }
