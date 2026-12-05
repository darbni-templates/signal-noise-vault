"""The public site: home, articles, search, sections, authors, tags, the sitemap and about."""

from flask import Blueprint, abort, current_app, render_template, request

from vault import db
from vault.archive import articles, authors, corrections, sections, tags
from vault.reports import most_read, sitemap
from vault.search import highlight, pagination, query_parser, ranking, related, snippets, suggest
from vault.util import dates

bp = Blueprint("public", __name__)


def page_size() -> int:
    return current_app.config["PAGE_SIZE"]


@bp.get("/")
def home():
    conn = db.connect()
    try:
        stories = articles.latest(conn)
    finally:
        conn.close()
    return render_template("home.html", stories=stories)


@bp.get("/articles/<int:article_id>")
def article(article_id):
    conn = db.connect()
    try:
        story = articles.get(conn, article_id)
        if story is None or not articles.is_public(story):
            abort(404)
        most_read.count_view(conn, article_id)
        story["tags"] = articles.tags_for(conn, article_id)
        notes = corrections.for_article(conn, article_id)
    finally:
        conn.close()
    return render_template(
        "article.html",
        story=story,
        corrections=notes,
        related=related.related_for(story),
        date=dates.long_date(story["published_at"]),
    )


@bp.get("/search")
def search():
    text = request.args.get("q", "").strip()
    query = query_parser.parse(text)
    number = pagination.page_number(request.args)
    conn = db.connect()
    try:
        ids = ranking.matching_ids(conn, query)
        page = pagination.page_of(len(ids), number, page_size())
        stories = articles.get_many(conn, pagination.window(ids, page))
        hint = suggest.did_you_mean(conn, query.terms[0]) if not ids and query.terms else None
    finally:
        conn.close()
    width = current_app.config["SNIPPET_WIDTH"]
    for story in stories:
        piece = snippets.make(story["body"], query.terms, width)
        story["snippet"] = highlight.mark(piece, query.terms)
    return render_template("search.html", q=text, stories=stories, page=page, hint=hint)


@bp.get("/sections")
def section_list():
    conn = db.connect()
    try:
        found = sections.all_sections(conn)
    finally:
        conn.close()
    return render_template("sections.html", sections=found)


@bp.get("/sections/<slug>")
def section(slug):
    number = pagination.page_number(request.args)
    conn = db.connect()
    try:
        found = sections.find(conn, slug)
        if found is None:
            abort(404)
        page, stories = sections.section_page(conn, found, number, page_size())
    finally:
        conn.close()
    return render_template("section.html", section=found, stories=stories, page=page)


@bp.get("/authors")
def author_list():
    conn = db.connect()
    try:
        found = authors.all_authors(conn)
    finally:
        conn.close()
    return render_template("authors.html", authors=found)


@bp.get("/authors/<slug>")
def author(slug):
    number = pagination.page_number(request.args)
    conn = db.connect()
    try:
        found = authors.find(conn, slug)
        if found is None:
            abort(404)
        page, stories = authors.author_page(conn, found, number, page_size())
    finally:
        conn.close()
    return render_template("author.html", author=found, stories=stories, page=page)


@bp.get("/tags")
def tag_list():
    conn = db.connect()
    try:
        found = tags.all_tags(conn)
    finally:
        conn.close()
    return render_template("tags.html", tags=found)


@bp.get("/tags/<slug>")
def tag(slug):
    conn = db.connect()
    try:
        found = tags.find(conn, slug)
        if found is None:
            abort(404)
        stories = tags.stories(conn, found)
    finally:
        conn.close()
    return render_template("tag.html", tag=found, stories=stories)


@bp.get("/sitemap.xml")
def sitemap_xml():
    conn = db.connect()
    try:
        found = sitemap.entries(conn)
    finally:
        conn.close()
    body = render_template("sitemap.xml", entries=found, base=request.host_url.rstrip("/"))
    return body, 200, {"Content-Type": "application/xml"}


@bp.get("/about")
def about():
    return render_template("about.html")


@bp.app_errorhandler(404)
def not_found(error):
    return render_template("errors/404.html"), 404
