"""Authors and the author page: an author's stories, newest first, PAGE_SIZE at a time."""

from vault.archive.articles import COLUMNS, FROM
from vault.search import pagination


def all_authors(conn) -> list[dict]:
    rows = conn.execute("SELECT id, slug, name FROM authors ORDER BY name").fetchall()
    return [dict(row) for row in rows]


def find(conn, slug: str) -> dict | None:
    row = conn.execute("SELECT id, slug, name, bio FROM authors WHERE slug = ?", (slug,)).fetchone()
    return dict(row) if row else None


def author_page(conn, author: dict, number: int, size: int):
    """(the page, its stories) for one author."""
    (total,) = conn.execute(
        "SELECT count(*) FROM articles WHERE author_id = ?", (author["id"],)
    ).fetchone()
    page = pagination.page_of(total, number, size)
    rows = conn.execute(
        f"SELECT {COLUMNS}{FROM} WHERE articles.author_id = ?"
        " ORDER BY articles.published_at DESC, articles.id DESC LIMIT ? OFFSET ?",
        (author["id"], page.size, page.offset),
    ).fetchall()
    return page, [dict(row) for row in rows]
