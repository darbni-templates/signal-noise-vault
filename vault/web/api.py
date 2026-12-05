"""The partner API: JSON for Gulf Wire and Bahrain Radio. Every route needs the partner's key."""

from flask import Blueprint, current_app, request

from vault import db
from vault.archive import articles
from vault.search import api_search, pagination, query_parser
from vault.util import dates
from vault.web.auth import partner_required

bp = Blueprint("api", __name__)
LIST_SIZE = 50


@bp.get("/api/articles")
@partner_required
def article_list():
    """The newest stories, LIST_SIZE at a time (?page=2 for the next ones)."""
    number = max(1, request.args.get("page", 1, type=int))
    conn = db.connect()
    try:
        rows = conn.execute(
            f"SELECT {articles.COLUMNS}{articles.FROM}"
            " ORDER BY articles.published_at DESC, articles.id DESC LIMIT ? OFFSET ?",
            (LIST_SIZE, (number - 1) * LIST_SIZE),
        ).fetchall()
    finally:
        conn.close()
    return {"page": number, "articles": [articles.as_json(dict(row), dates) for row in rows]}


@bp.get("/api/articles/<int:article_id>")
@partner_required
def article_detail(article_id):
    conn = db.connect()
    try:
        story = articles.get(conn, article_id)
        found_tags = articles.tags_for(conn, article_id) if story else []
    finally:
        conn.close()
    if story is None:
        return {"error": "unknown article"}, 404
    return {
        **articles.as_json(story, dates),
        "body": story["body"],
        "tags": [tag["slug"] for tag in found_tags],
    }


@bp.get("/api/search")
@partner_required
def search():
    text = request.args.get("q", "").strip()
    if not text:
        return {"error": "empty query"}, 400
    number = pagination.page_number(request.args)
    conn = db.connect()
    try:
        found = api_search.search(conn, text)
    finally:
        conn.close()
    page = pagination.page_of(len(found), number, current_app.config["PAGE_SIZE"])
    terms = query_parser.parse(text).terms
    width = current_app.config["SNIPPET_WIDTH"]
    return {
        "query": text,
        "total": page.total,
        "page": page.number,
        "pages": page.pages,
        "results": [api_search.as_json(a, terms, width) for a in pagination.window(found, page)],
    }
