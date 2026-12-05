"""The weekly newsletter: for each section, the most read stories of a week (Sunday to Saturday).
The staff copy it into the mailing tool every Sunday morning."""

from datetime import date, timedelta

from vault.archive import sections
from vault.util import text

PER_SECTION = 3


def week_of(day: date) -> tuple[date, date]:
    """The Sunday that starts the week of `day`, and the Saturday that ends it."""
    start = day - timedelta(days=(day.weekday() + 1) % 7)
    return start, start + timedelta(days=6)


def most_read_in(conn, section_id: int, start: date, end: date) -> list[dict]:
    rows = conn.execute(
        "SELECT articles.id, articles.headline, articles.body, SUM(daily_views.views) AS views"
        " FROM daily_views JOIN articles ON articles.id = daily_views.article_id"
        " WHERE articles.section_id = ? AND daily_views.day BETWEEN ? AND ?"
        " AND articles.status = 'published'"
        " GROUP BY articles.id ORDER BY views DESC, articles.id LIMIT ?",
        (section_id, start.isoformat(), end.isoformat(), PER_SECTION),
    ).fetchall()
    return [
        {
            "id": row["id"],
            "headline": row["headline"],
            "teaser": text.excerpt(row["body"], 140),
            "views": row["views"],
        }
        for row in rows
    ]


def build(conn, day: date) -> dict:
    start, end = week_of(day)
    blocks = []
    for section in sections.all_sections(conn):
        stories = most_read_in(conn, section["id"], start, end)
        if stories:
            blocks.append({"section": section["name"], "stories": stories})
    return {"start": start, "end": end, "blocks": blocks}


def as_text(letter: dict) -> str:
    """The newsletter as plain text, for the mailing tool."""
    lines = [f"Harbour Ledger: the week of {letter['start']:%d %B %Y}", ""]
    for block in letter["blocks"]:
        lines.append(block["section"].upper())
        for story in block["stories"]:
            lines.append(f"- {story['headline']}: {story['teaser']}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
