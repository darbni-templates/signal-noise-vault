"""Stories the staff are still working on: drafts, and published stories under an embargo."""

from vault import clock
from vault.archive.articles import COLUMNS, FROM


def waiting(conn) -> list[dict]:
    """Every draft and every story whose embargo is not over, newest first."""
    rows = conn.execute(
        f"SELECT {COLUMNS}{FROM} WHERE articles.status = 'draft'"
        " OR (articles.embargo_until IS NOT NULL AND articles.embargo_until > ?)"
        " ORDER BY articles.published_at DESC, articles.id DESC",
        (clock.utc_stamp(),),
    ).fetchall()
    return [dict(row) for row in rows]


def publish(conn, article_id: int) -> bool:
    """Publish a draft now. False if it was not a draft."""
    cursor = conn.execute(
        "UPDATE articles SET status = 'published', published_at = ?, updated_at = ?"
        " WHERE id = ? AND status = 'draft'",
        (clock.utc_stamp(), clock.utc_stamp(), article_id),
    )
    return cursor.rowcount == 1
