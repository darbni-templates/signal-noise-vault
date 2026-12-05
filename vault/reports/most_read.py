"""Most read: every time a reader opens an article page, count_view adds one to its views, in all
and for the day. The staff see the top stories at /staff/most-read."""

from flask import Blueprint, render_template

from vault import clock, db
from vault.web.auth import staff_required

bp = Blueprint("most_read", __name__)


def count_view(conn, article_id: int) -> None:
    """One more view of the article, in all and today."""
    row = conn.execute(
        "SELECT views FROM article_views WHERE article_id = ?", (article_id,)
    ).fetchone()
    if row is None:
        conn.execute("INSERT INTO article_views (article_id, views) VALUES (?, 1)", (article_id,))
    else:
        conn.execute(
            "UPDATE article_views SET views = ? WHERE article_id = ?", (row[0] + 1, article_id)
        )
    day = clock.utc_stamp()[:10]
    today = conn.execute(
        "SELECT views FROM daily_views WHERE article_id = ? AND day = ?", (article_id, day)
    ).fetchone()
    if today is None:
        conn.execute(
            "INSERT INTO daily_views (article_id, day, views) VALUES (?, ?, 1)", (article_id, day)
        )
    else:
        conn.execute(
            "UPDATE daily_views SET views = ? WHERE article_id = ? AND day = ?",
            (today[0] + 1, article_id, day),
        )
    conn.commit()


def top(conn, limit: int = 10) -> list[dict]:
    rows = conn.execute(
        "SELECT articles.id, articles.headline, article_views.views FROM article_views"
        " JOIN articles ON articles.id = article_views.article_id"
        " ORDER BY article_views.views DESC, articles.id LIMIT ?",
        (limit,),
    ).fetchall()
    return [dict(row) for row in rows]


@bp.get("/staff/most-read")
@staff_required
def most_read_page():
    conn = db.connect()
    try:
        stories = top(conn)
    finally:
        conn.close()
    return render_template("staff/most_read.html", stories=stories)
