"""Reader comments: readers post under a public story; staff approve or reject them."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from vault import db
from vault.archive import articles, comments
from vault.util import forms
from vault.web.auth import staff_required

bp = Blueprint("comments", __name__)


@bp.post("/articles/<int:article_id>/comments")
def post_comment(article_id):
    conn = db.connect()
    try:
        story = articles.get(conn, article_id)
        if story is None or not articles.is_public(story):
            abort(404)
        try:
            name = forms.text_field(request.form, "name", "Your name", comments.NAME_MAX)
            text = forms.text_field(request.form, "text", "Your comment", comments.TEXT_MAX)
        except forms.FormError as exc:
            flash(str(exc))
            return redirect(url_for("public.article", article_id=article_id)), 303
        comments.add(conn, article_id, name, text)
        conn.commit()
    finally:
        conn.close()
    flash("Thank you. Your comment will appear once our moderators have read it.")
    return redirect(url_for("public.article", article_id=article_id)), 303


@bp.get("/staff/comments")
@staff_required
def queue():
    conn = db.connect()
    try:
        waiting = comments.pending(conn)
        numbers = comments.counts(conn)
    finally:
        conn.close()
    return render_template("staff/comments.html", waiting=waiting, numbers=numbers)


@bp.post("/staff/comments/<int:comment_id>/<action>")
@staff_required
def moderate(comment_id, action):
    status = {"approve": "approved", "reject": "rejected"}.get(action)
    if status is None:
        abort(404)
    conn = db.connect()
    try:
        changed = comments.set_status(conn, comment_id, status)
        conn.commit()
    finally:
        conn.close()
    if not changed:
        abort(404)
    return redirect(url_for("comments.queue"))
