CREATE TABLE corrections (
    id INTEGER PRIMARY KEY,
    article_id INTEGER NOT NULL REFERENCES articles (id),
    staff_id INTEGER NOT NULL REFERENCES staff (id),
    note TEXT NOT NULL,
    created_at TEXT NOT NULL          -- UTC
);
