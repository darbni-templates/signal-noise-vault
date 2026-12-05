-- 2025: notes the desk keeps on a story (legal checks, sources). Staff only, never public.
ALTER TABLE articles ADD COLUMN staff_note TEXT;
-- 2025: reader comments, shown only after a staff member approves them.
CREATE TABLE comments (
    id INTEGER PRIMARY KEY,
    article_id INTEGER NOT NULL REFERENCES articles (id),
    name TEXT NOT NULL,
    text TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',  -- pending, approved or rejected
    created_at TEXT NOT NULL                 -- UTC
);
CREATE INDEX comments_article ON comments (article_id, status);
-- The same year someone started partner summaries; the table was never used (web/summaries.py).
CREATE TABLE summaries_2025 (
    id INTEGER PRIMARY KEY,
    article_id INTEGER,
    text TEXT
);
