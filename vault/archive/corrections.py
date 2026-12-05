"""Corrections: when the desk fixes a published story, the new text replaces the old one and a
dated note says what changed."""

from vault import clock


class CorrectionError(ValueError):
    pass


def apply(conn, article_id: int, staff_id: int, body: str, note: str) -> int:
    """Replace the story's body and record the correction. Returns the correction's id."""
    body, note = body.strip(), note.strip()
    if not body or not note:
        raise CorrectionError("a correction needs the new text and a note")
    if conn.execute("SELECT 1 FROM articles WHERE id = ?", (article_id,)).fetchone() is None:
        raise CorrectionError("no such article")
    stamp = clock.utc_stamp()
    conn.execute(
        "UPDATE articles SET body = ?, updated_at = ? WHERE id = ?", (body, stamp, article_id)
    )
    cursor = conn.execute(
        "INSERT INTO corrections (article_id, staff_id, note, created_at) VALUES (?, ?, ?, ?)",
        (article_id, staff_id, note, stamp),
    )
    return cursor.lastrowid


def for_article(conn, article_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT id, note, created_at FROM corrections WHERE article_id = ? ORDER BY id",
        (article_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def recent(conn, limit: int = 10) -> list[dict]:
    rows = conn.execute(
        "SELECT corrections.id, corrections.article_id, corrections.note, corrections.created_at,"
        " articles.headline, staff.name AS staff_name FROM corrections"
        " JOIN articles ON articles.id = corrections.article_id"
        " JOIN staff ON staff.id = corrections.staff_id"
        " ORDER BY corrections.id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [dict(row) for row in rows]
