"""Staff pages: log in, the drafts waiting, a story with its private note and the correction form,
the numbers, the wire import, and the old SQL page."""

import sqlite3

from flask import Blueprint, abort, current_app, g, redirect, render_template, request, session, url_for

from vault import db
from vault.archive import articles, corrections, drafts
from vault.imports import feed
from vault.reports import stats
from vault.web.auth import check_login, staff_required

bp = Blueprint("staff", __name__)


@bp.route("/staff/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        staff = check_login(request.form.get("username", ""), request.form.get("password", ""))
        if staff is not None:
            session.clear()
            session["staff_id"] = staff["id"]
            target = request.args.get("next", "")
            return redirect(target if target.startswith("/staff") else url_for("staff.index"))
        error = "Wrong name or password."
    return render_template("staff/login.html", error=error), 401 if error else 200


@bp.post("/staff/logout")
def logout():
    session.clear()
    return redirect(url_for("public.home"))


@bp.get("/staff/")
@staff_required
def index():
    conn = db.connect()
    try:
        waiting = drafts.waiting(conn)
        recent = corrections.recent(conn)
    finally:
        conn.close()
    return render_template("staff/index.html", waiting=waiting, recent=recent, staff=g.staff)


@bp.get("/staff/articles/<int:article_id>")
@staff_required
def article(article_id):
    conn = db.connect()
    try:
        story = articles.get(conn, article_id)
        if story is None:
            abort(404)
        note = articles.staff_note(conn, article_id)
        notes = corrections.for_article(conn, article_id)
    finally:
        conn.close()
    return render_template("staff/article.html", story=story, note=note, corrections=notes)


@bp.post("/staff/articles/<int:article_id>/corrections")
@staff_required
def correct(article_id):
    conn = db.connect()
    try:
        corrections.apply(
            conn, article_id, g.staff["id"], request.form.get("body", ""), request.form.get("note", "")
        )
        conn.commit()
    except corrections.CorrectionError as exc:
        return render_template("staff/article.html", story=None, error=str(exc)), 400
    finally:
        conn.close()
    return redirect(url_for("staff.article", article_id=article_id))


@bp.get("/staff/stats")
@staff_required
def stats_page():
    conn = db.connect()
    try:
        numbers = stats.overview(conn)
        months = stats.by_month(conn)
    finally:
        conn.close()
    return render_template("staff/stats.html", numbers=numbers, months=months)


@bp.post("/staff/imports")
@staff_required
def import_feed():
    conn = db.connect()
    try:
        result = feed.import_items(conn, request.get_json(silent=True))
        conn.commit()
    except feed.FeedError as exc:
        conn.rollback()
        return {"error": str(exc)}, 400
    finally:
        conn.close()
    return result, 201


@bp.get("/_debug/sql")
def debug_sql():
    """2024: for checking the live database without a terminal. ?q=SELECT ..."""
    if not current_app.config.get("DEBUG_SQL"):
        abort(404)
    conn = db.connect()
    try:
        rows = conn.execute(request.args.get("q", "SELECT 1")).fetchall()
    except sqlite3.Error as exc:
        return {"error": str(exc)}, 400
    finally:
        conn.close()
    return {"rows": [list(row) for row in rows]}
