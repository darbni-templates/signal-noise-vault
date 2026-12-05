-- Every story the paper has, published or not. Times are UTC text to the minute
-- ("2026-11-23T21:40"); Bahrain is UTC+3.
CREATE TABLE articles (
    id INTEGER PRIMARY KEY,
    section_id INTEGER NOT NULL REFERENCES sections (id),
    author_id INTEGER NOT NULL REFERENCES authors (id),
    status TEXT NOT NULL DEFAULT 'draft',  -- draft or published
    headline TEXT NOT NULL,
    body TEXT NOT NULL,
    published_at TEXT NOT NULL,
    embargo_until TEXT,                    -- UTC; NULL: no embargo
    updated_at TEXT
);
CREATE INDEX articles_section ON articles (section_id);
CREATE INDEX articles_author ON articles (author_id);
