-- The search index: how often each word (as search/tokenize.py makes it) is in each article,
-- headline and body together. search/indexer.py writes it; nothing else should.
CREATE TABLE terms (
    term TEXT NOT NULL,
    article_id INTEGER NOT NULL,
    tf INTEGER NOT NULL,
    PRIMARY KEY (term, article_id)
);
CREATE INDEX terms_article ON terms (article_id);
