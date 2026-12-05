"""Keeps the search index (the terms table) in step with the articles.

Call reindex() after anything that changes an article's headline or body: the search reads only
the index, never the articles' text.
"""

from vault.search import tokenize


def article_text(row) -> str:
    return f"{row['headline']} {row['body']}"


def reindex(conn, article_id: int) -> int:
    """Rebuild the index rows of one article. Returns how many words it has."""
    row = conn.execute(
        "SELECT headline, body FROM articles WHERE id = ?", (article_id,)
    ).fetchone()
    conn.execute("DELETE FROM terms WHERE article_id = ?", (article_id,))
    if row is None:
        return 0
    found = tokenize.counts(article_text(row))
    conn.executemany(
        "INSERT INTO terms (term, article_id, tf) VALUES (?, ?, ?)",
        [(term, article_id, tf) for term, tf in found.items()],
    )
    return len(found)


def index_all(conn) -> int:
    """Rebuild the whole index. Slow on the live archive: only for repairs."""
    conn.execute("DELETE FROM terms")
    total = 0
    for (article_id,) in conn.execute("SELECT id FROM articles").fetchall():
        total += reindex(conn, article_id)
    return total


def indexed_ids(conn) -> set[int]:
    return {row[0] for row in conn.execute("SELECT DISTINCT article_id FROM terms")}
