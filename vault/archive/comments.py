"""Reader comments. A new comment waits (pending) until a staff member approves or rejects it;
only approved comments are shown under a story."""

from vault import clock, db

STATUSES = ("pending", "approved", "rejected")
NAME_MAX = 60
TEXT_MAX = 1000
# 2025: comments that look like advertising wait longer: they are kept for a second look.
SPAM_WORDS = ("http://", "https://", "www.", "discount", "whatsapp me")


def looks_like_spam(text: str) -> bool:
    lower = text.lower()
    return any(word in lower for word in SPAM_WORDS)


def add(conn, article_id: int, name: str, text: str) -> int:
    cursor = conn.execute(
        "INSERT INTO comments (article_id, name, text, status, created_at)"
        " VALUES (?, ?, ?, 'pending', ?)",
        (article_id, name, text, clock.utc_stamp()),
    )
    return cursor.lastrowid


def approved_for(conn, article_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT id, name, text, created_at FROM comments"
        " WHERE article_id = ? AND status = 'approved' ORDER BY id",
        (article_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def pending(conn) -> list[dict]:
    rows = conn.execute(
        "SELECT comments.id, comments.article_id, comments.name, comments.text,"
        " comments.created_at, articles.headline FROM comments"
        " JOIN articles ON articles.id = comments.article_id"
        " WHERE comments.status = 'pending' ORDER BY comments.id"
    ).fetchall()
    found = [dict(row) for row in rows]
    for comment in found:
        comment["spam"] = looks_like_spam(comment["text"])
    return found


def set_status(conn, comment_id: int, status: str) -> bool:
    """Approve or reject a pending comment. False if there is no such pending comment."""
    if status not in STATUSES[1:]:
        raise ValueError(status)
    cursor = conn.execute(
        "UPDATE comments SET status = ? WHERE id = ? AND status = 'pending'", (status, comment_id)
    )
    return cursor.rowcount == 1


def counts(conn) -> dict[str, int]:
    rows = conn.execute("SELECT status, count(*) FROM comments GROUP BY status").fetchall()
    found = {status: 0 for status in STATUSES}
    found.update({row[0]: row[1] for row in rows})
    return found


def shown_under(article_id: int) -> list[dict]:
    """For templates: the approved comments of a story (a Jinja global, see create_app)."""
    conn = db.connect()
    try:
        return approved_for(conn, article_id)
    finally:
        conn.close()
