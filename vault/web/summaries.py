"""Partner summaries: a short AI summary of a story for the partners' apps.

2025: started and never finished. The routes are here so partners get a clear answer, and the
table summaries_2025 was never used.
"""

from flask import Blueprint

bp = Blueprint("summaries", __name__)
NOT_YET = {"error": "summaries are not available yet"}


@bp.get("/api/partner/summaries/<int:article_id>")
def partner_summary(article_id):
    return NOT_YET, 501


@bp.post("/staff/articles/<int:article_id>/summary")
def make_summary(article_id):
    return NOT_YET, 501
