"""/print: the day's stories as a printable page (/print?day=2026-11-23)."""

from flask import Blueprint, abort, render_template, request

from vault import clock, db
from vault.archive import articles
from vault.print_edition import layout
from vault.util import dates

bp = Blueprint("print_edition", __name__)


@bp.get("/print")
def print_page():
    day = request.args.get("day") or clock.now().date().isoformat()
    if len(day) != 10:
        abort(404)
    conn = db.connect()
    try:
        rows = conn.execute(
            f"SELECT {articles.COLUMNS}{articles.FROM} WHERE substr(articles.published_at, 1, 10) = ?"
            " ORDER BY articles.id",
            (day,),
        ).fetchall()
    finally:
        conn.close()
    stories = [dict(row) for row in rows if articles.is_public(row)]
    return render_template(
        "print/edition.html", day=day, page=layout.front_page(stories), dates=dates
    )
