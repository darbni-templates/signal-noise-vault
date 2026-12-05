"""RSS feeds: the newest public stories of a section, for feed readers and the radio's app."""

from datetime import datetime, timezone
from email.utils import format_datetime

from vault import clock
from vault.archive import articles
from vault.util import text

FEED_SIZE = 20


def rfc822(stamp: str) -> str:
    """A stored UTC time as RSS wants it: "Mon, 23 Nov 2026 21:40:00 +0000"."""
    moment = datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc)
    return format_datetime(moment)


def section_items(conn, section: dict) -> list[dict]:
    rows = conn.execute(
        f"SELECT {articles.COLUMNS}{articles.FROM} WHERE articles.section_id = ?"
        " ORDER BY articles.published_at DESC, articles.id DESC LIMIT ?",
        (section["id"], FEED_SIZE * 2),
    ).fetchall()
    now_utc = clock.utc_stamp()
    items = []
    for row in rows:
        if not articles.is_public(row, now_utc):
            continue  # a feed is public: never a draft or an embargoed story
        items.append(
            {
                "id": row["id"],
                "title": row["headline"],
                "summary": text.excerpt(row["body"], 240),
                "author": row["author_name"],
                "published": rfc822(row["published_at"]),
            }
        )
    return items[:FEED_SIZE]
