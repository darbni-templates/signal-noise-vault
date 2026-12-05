"""CSV exports for the staff: the stories of a month, with their numbers, for the board's report."""

import csv
import io

from vault.archive.articles import COLUMNS, FROM

FIELDS = ["id", "published_at", "section", "author", "status", "headline", "views", "corrections"]


def month_rows(conn, month: str) -> list[dict]:
    """Every story published (UTC) in the month "2026-11", oldest first."""
    rows = conn.execute(
        f"SELECT {COLUMNS},"
        " (SELECT views FROM article_views WHERE article_id = articles.id) AS views,"
        " (SELECT count(*) FROM corrections WHERE article_id = articles.id) AS corrections"
        f"{FROM} WHERE substr(articles.published_at, 1, 7) = ?"
        " ORDER BY articles.published_at, articles.id",
        (month,),
    ).fetchall()
    return [
        {
            "id": row["id"],
            "published_at": row["published_at"],
            "section": row["section_name"],
            "author": row["author_name"],
            "status": row["status"],
            "headline": row["headline"],
            "views": row["views"] or 0,
            "corrections": row["corrections"],
        }
        for row in rows
    ]


def to_csv(rows: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()
