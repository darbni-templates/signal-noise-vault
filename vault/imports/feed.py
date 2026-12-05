"""The wire feed: the staff upload the feed's JSON, a list of stories:

    [{"guid": "gw-2026-11-24-001", "headline": "...", "body": "<p>...</p>", "section": "gulf",
      "author": "fatima-bucheeri", "published_at": "2026-11-24T05:00"}, ...]

Each new story becomes a published article and goes into the search index. A guid that was
imported before is skipped.
"""

from vault import clock
from vault.imports import cleaning
from vault.search import indexer

REQUIRED = ("guid", "headline", "body", "section", "author", "published_at")


class FeedError(ValueError):
    pass


def read_item(item) -> dict:
    if not isinstance(item, dict):
        raise FeedError("every story must be an object")
    missing = [key for key in REQUIRED if not isinstance(item.get(key), str) or not item[key]]
    if missing:
        raise FeedError(f"a story is missing {', '.join(missing)}")
    return {
        "guid": item["guid"],
        "headline": cleaning.clean_headline(item["headline"]),
        "body": cleaning.clean_body(item["body"]),
        "section": item["section"],
        "author": item["author"],
        "published_at": item["published_at"][:16],
    }


def lookup(conn, table: str, slug: str) -> int:
    row = conn.execute(f"SELECT id FROM {table} WHERE slug = ?", (slug,)).fetchone()
    if row is None:
        raise FeedError(f"unknown {table[:-1]} {slug!r}")
    return row[0]


def import_items(conn, items) -> dict:
    """Import the feed's stories. Returns {"imported": [article ids], "skipped": [guids]}."""
    if not isinstance(items, list):
        raise FeedError("the feed must be a list of stories")
    stories = [read_item(item) for item in items]
    imported, skipped = [], []
    for story in stories:
        known = conn.execute("SELECT 1 FROM imports WHERE guid = ?", (story["guid"],)).fetchone()
        if known:
            skipped.append(story["guid"])
            continue
        cursor = conn.execute(
            "INSERT INTO articles (section_id, author_id, status, headline, body, published_at)"
            " VALUES (?, ?, 'published', ?, ?, ?)",
            (
                lookup(conn, "sections", story["section"]),
                lookup(conn, "authors", story["author"]),
                story["headline"],
                story["body"],
                story["published_at"],
            ),
        )
        article_id = cursor.lastrowid
        conn.execute(
            "INSERT INTO imports (guid, article_id, imported_at) VALUES (?, ?, ?)",
            (story["guid"], article_id, clock.utc_stamp()),
        )
        indexer.reindex(conn, article_id)
        imported.append(article_id)
    return {"imported": imported, "skipped": skipped}
