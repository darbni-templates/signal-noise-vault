-- How often each article was read: in all, and per day.
CREATE TABLE article_views (
    article_id INTEGER PRIMARY KEY,
    views INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE daily_views (
    article_id INTEGER NOT NULL,
    day TEXT NOT NULL,               -- "2026-11-24"
    views INTEGER NOT NULL DEFAULT 0
);
