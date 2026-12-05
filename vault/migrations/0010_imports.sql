-- Stories that came in from the wire feed, so a story sent twice is not imported twice.
CREATE TABLE imports (
    guid TEXT PRIMARY KEY,
    article_id INTEGER NOT NULL REFERENCES articles (id),
    imported_at TEXT NOT NULL
);
