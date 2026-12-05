"""Ranks the articles that match a query, from the index.

An article matches when it has every term and none of the excluded ones. The score is how often
the terms are in it (headline and body); ties go to the newer article, then the higher id.
"""

from vault.search.query_parser import Query


def placeholders(values) -> str:
    return ", ".join("?" for _ in values)


def matching_ids(conn, query: Query) -> list[int]:
    """The ids of the matching articles, best first."""
    if query.empty:
        return []
    sql = (
        "SELECT terms.article_id, SUM(terms.tf) AS score FROM terms"
        " JOIN articles ON articles.id = terms.article_id"
        f" WHERE terms.term IN ({placeholders(query.terms)})"
        " GROUP BY terms.article_id HAVING COUNT(DISTINCT terms.term) = ?"
        " ORDER BY score DESC, articles.published_at DESC, articles.id DESC"
    )
    rows = conn.execute(sql, [*query.terms, len(query.terms)]).fetchall()
    ids = [row[0] for row in rows]
    if query.excluded:
        left_out = {
            row[0]
            for row in conn.execute(
                f"SELECT article_id FROM terms WHERE term IN ({placeholders(query.excluded)})",
                query.excluded,
            )
        }
        ids = [article_id for article_id in ids if article_id not in left_out]
    return ids
