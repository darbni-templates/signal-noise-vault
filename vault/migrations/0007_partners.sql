-- News partners that read our API (Gulf Wire, Bahrain Radio). The key is sent as ?key=.
CREATE TABLE partners (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    api_key TEXT NOT NULL
);
