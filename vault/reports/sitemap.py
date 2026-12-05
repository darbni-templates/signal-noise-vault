"""The sitemap for search engines: every article page with the day it came out."""

from vault.util import dates


def entries(conn) -> list[dict]:
    rows = conn.execute(
        "SELECT id, published_at, updated_at FROM articles ORDER BY id"
    ).fetchall()
    return [
        {
            "path": f"/articles/{row['id']}",
            "lastmod": dates.local_date(row["updated_at"] or row["published_at"]),
        }
        for row in rows
    ]
