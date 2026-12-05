"""Report pages: the RSS feeds (public), the weekly newsletter and the CSV export (staff)."""

from datetime import date

from flask import Blueprint, abort, render_template, request

from vault import clock, db
from vault.archive import sections
from vault.reports import exports, feeds, newsletter
from vault.util import forms
from vault.web.auth import staff_required

bp = Blueprint("reports", __name__)


@bp.get("/feeds/<slug>.xml")
def section_feed(slug):
    conn = db.connect()
    try:
        section = sections.find(conn, slug)
        if section is None:
            abort(404)
        items = feeds.section_items(conn, section)
    finally:
        conn.close()
    body = render_template(
        "feed.xml", section=section, items=items, base=request.host_url.rstrip("/")
    )
    return body, 200, {"Content-Type": "application/rss+xml"}


@bp.get("/staff/newsletter")
@staff_required
def newsletter_page():
    try:
        day = forms.day_field(request.args, "day")
    except forms.FormError as exc:
        return {"error": str(exc)}, 400
    when = date.fromisoformat(day) if day else clock.now().date()
    conn = db.connect()
    try:
        letter = newsletter.build(conn, when)
    finally:
        conn.close()
    if request.args.get("format") == "text":
        return newsletter.as_text(letter), 200, {"Content-Type": "text/plain; charset=utf-8"}
    return render_template("staff/newsletter.html", letter=letter)


@bp.get("/staff/exports/articles.csv")
@staff_required
def export_month():
    try:
        month = forms.month_field(request.args) or clock.now().strftime("%Y-%m")
    except forms.FormError as exc:
        return {"error": str(exc)}, 400
    conn = db.connect()
    try:
        rows = exports.month_rows(conn, month)
    finally:
        conn.close()
    headers = {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": f'attachment; filename="articles-{month}.csv"',
    }
    return exports.to_csv(rows), 200, headers
