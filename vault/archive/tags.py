"""Tags and the tag page: every story with a tag, newest first."""

from vault.archive.articles import COLUMNS, FROM


def all_tags(conn) -> list[dict]:
    rows = conn.execute(
        "SELECT tags.slug, tags.name, count(article_tags.article_id) AS stories FROM tags"
        " LEFT JOIN article_tags ON article_tags.tag_id = tags.id"
        " GROUP BY tags.id ORDER BY tags.name"
    ).fetchall()
    return [dict(row) for row in rows]


def find(conn, slug: str) -> dict | None:
    row = conn.execute("SELECT id, slug, name FROM tags WHERE slug = ?", (slug,)).fetchone()
    return dict(row) if row else None


def stories(conn, tag: dict) -> list[dict]:
    rows = conn.execute(
        f"SELECT {COLUMNS}{FROM} JOIN article_tags ON article_tags.article_id = articles.id"
        " WHERE article_tags.tag_id = ? ORDER BY articles.published_at DESC, articles.id DESC",
        (tag["id"],),
    ).fetchall()
    return [dict(row) for row in rows]


def tag_ids_of(conn, article_id: int) -> list[int]:
    rows = conn.execute(
        "SELECT tag_id FROM article_tags WHERE article_id = ?", (article_id,)
    ).fetchall()
    return [row[0] for row in rows]
