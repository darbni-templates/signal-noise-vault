"""Sections and the section page: every story of a section, newest first, PAGE_SIZE at a time."""

from vault import clock
from vault.archive import articles
from vault.search import pagination


def all_sections(conn) -> list[dict]:
    rows = conn.execute("SELECT id, slug, name FROM sections ORDER BY position, id").fetchall()
    return [dict(row) for row in rows]


def find(conn, slug: str) -> dict | None:
    row = conn.execute("SELECT id, slug, name FROM sections WHERE slug = ?", (slug,)).fetchone()
    return dict(row) if row else None


def section_page(conn, section: dict, number: int, size: int):
    """(the page, its stories) for one section. Readers never see drafts or embargoed stories."""
    rows = conn.execute(
        "SELECT * FROM articles WHERE section_id = ? ORDER BY published_at DESC, id DESC",
        (section["id"],),
    ).fetchall()
    now_utc = clock.utc_stamp()
    visible = [row for row in rows if articles.is_public(row, now_utc)]
    page = pagination.page_of(len(visible), number, size)
    stories = []
    for row in pagination.window(visible, page):
        story = dict(row)
        author = conn.execute(
            "SELECT name, slug FROM authors WHERE id = ?", (row["author_id"],)
        ).fetchone()
        story["author_name"], story["author_slug"] = author["name"], author["slug"]
        story["tags"] = articles.tags_for(conn, row["id"])
        stories.append(story)
    return page, stories


def counts(conn) -> dict[int, int]:
    """How many stories each section has (all of them, for the staff)."""
    rows = conn.execute("SELECT section_id, count(*) FROM articles GROUP BY section_id").fetchall()
    return {row[0]: row[1] for row in rows}
