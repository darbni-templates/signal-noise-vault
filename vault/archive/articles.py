"""Articles as the pages and the API use them.

A reader may see an article only when it is published and its embargo (if any) is over: see
is_public. Drafts and embargoed stories are for the staff.
"""

from vault import clock

COLUMNS = (
    "articles.id, articles.headline, articles.body, articles.status, articles.published_at,"
    " articles.embargo_until, articles.updated_at, articles.section_id, articles.author_id,"
    " sections.slug AS section_slug, sections.name AS section_name,"
    " authors.slug AS author_slug, authors.name AS author_name"
)
FROM = (
    " FROM articles JOIN sections ON sections.id = articles.section_id"
    " JOIN authors ON authors.id = articles.author_id"
)


def is_public(article, now_utc: str | None = None) -> bool:
    """Published, and not under an embargo any more."""
    now_utc = now_utc or clock.utc_stamp()
    if article["status"] != "published":
        return False
    return article["embargo_until"] is None or article["embargo_until"] <= now_utc


def get(conn, article_id: int) -> dict | None:
    """One article with its section and author, published or not."""
    row = conn.execute(f"SELECT {COLUMNS}{FROM} WHERE articles.id = ?", (article_id,)).fetchone()
    return dict(row) if row else None


def get_many(conn, ids: list[int]) -> list[dict]:
    """The articles with these ids, in the same order. Unknown ids are skipped."""
    if not ids:
        return []
    marks = ", ".join("?" for _ in ids)
    rows = conn.execute(f"SELECT {COLUMNS}{FROM} WHERE articles.id IN ({marks})", ids).fetchall()
    by_id = {row["id"]: dict(row) for row in rows}
    return [by_id[i] for i in ids if i in by_id]


def tags_for(conn, article_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT tags.slug, tags.name FROM tags JOIN article_tags ON article_tags.tag_id = tags.id"
        " WHERE article_tags.article_id = ? ORDER BY tags.name",
        (article_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def latest(conn, limit: int = 10) -> list[dict]:
    """The newest stories readers may see, for the home page."""
    rows = conn.execute(
        f"SELECT {COLUMNS}{FROM} ORDER BY articles.published_at DESC, articles.id DESC LIMIT ?",
        (limit * 3,),
    ).fetchall()
    now_utc = clock.utc_stamp()
    return [dict(row) for row in rows if is_public(row, now_utc)][:limit]


def staff_note(conn, article_id: int) -> str | None:
    """The desk's private note on a story. Staff only: never on a public page or in the API."""
    row = conn.execute("SELECT staff_note FROM articles WHERE id = ?", (article_id,)).fetchone()
    return row["staff_note"] if row else None


def as_json(article: dict, dates) -> dict:
    """An article as the API sends it."""
    return {
        "id": article["id"],
        "headline": article["headline"],
        "section": article["section_slug"],
        "author": article["author_name"],
        "date": dates.local_date(article["published_at"]),
    }
