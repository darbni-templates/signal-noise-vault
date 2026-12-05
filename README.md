# Harbour Ledger archive

The archive site of Harbour Ledger, a Bahraini daily newspaper: every story since 2019, with
search, section, writer and tag pages, an RSS feed per section, the partner API that Gulf Wire and
Bahrain Radio use, and the staff pages (drafts, corrections, comments, the wire import, numbers).
It has run for years and many people have worked on it. Signal & Noise took it over this month.
Read `COMPANY.md` first: it has the house rules.

## Your tasks
**Your exact task is in Darbni.** Open the task there and read its page: it has the paths, the
texts and the values (page size, header names, limits) for YOUR version. Every intern gets their
own version, so a solution copied from someone else will fail the tests.

The code works, mostly. Readers and partners have reported bugs; your tasks name them. Before you
change a module, read who else uses it: many modules are shared (the tokenizer, the pagination,
the article queries).

## Run it
```
python -m venv .venv
.venv\Scripts\activate          # Windows (on macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
flask --app vault run --debug
```
Open http://127.0.0.1:5000. The database is `vault.sqlite`; delete it to start over. The demo
archive has 120 published stories (ids 1 to 120) and, in the Opinion section, 6 drafts and 3
embargoed stories (ids 121 to 129).

Staff log in at `/staff/login`: `editor` / `ledger-editor-2026` (also `night`, `archive` and `web`,
with `ledger-<name>-2026`). Partners send their API key: Gulf Wire `gw-7f3k9q2m`, Bahrain Radio
`br-4n8t6x1p`, for example `/api/articles?key=gw-7f3k9q2m`.

## Test it
```
pytest
```
These tests are yours to run and extend. Darbni runs its own hidden tests on every submission,
each on a new, empty database: whatever your app needs must be created by `create_app`, from
`vault/migrations/`.

## The database: migrations
`create_app` runs the `.sql` files in `vault/migrations/` in name order, each only ONCE per
database (the table `applied_migrations` remembers which ran). So:
- a new table, index or column goes in a NEW file. Your task page names the file (for example
  `0014_views_daily.sql`): use that exact name, so the files of your tasks never clash;
- a column you add to an existing table must allow NULL or have a DEFAULT;
- never edit a file that already ran: a database that has it never sees the change.
`0012_demo.sql` is the demo archive. It was written by a script: never edit it.

## Times
The database stores times in UTC, to the minute: `2026-11-23T21:40`. Bahrain is UTC+3, so that
story came out on 24 November in Bahrain. Get the time from `vault/clock.py` (`clock.now()` in
Bahrain time, `clock.utc_stamp()` as the database stores it), never `datetime.now()`: tests set
the time with the app's `NOW` setting (Bahrain time), like `tests/conftest.py`.

## Who may see what
- Readers see a story only when it is published and its embargo (if any) is over:
  `archive/articles.is_public`. Drafts and embargoed stories are for the staff.
- Staff pages (`/staff/...`) need a login (a session cookie).
- The partner API (`/api/...`) needs a partner's key.
- A story's `staff_note` is private: never on a public page, in the API or in an AI prompt.

## The AI rule
All AI calls go through `vault/ai.py`. Always call it like this:
```python
from vault import ai

reply = ai.ask_llm(prompt)
```
Not `from vault.ai import ask_llm`: Darbni's tests swap `ai.ask_llm` for a fake model, and that
import would keep the real one. Darbni also checks the code for that import in AI tasks. `ask_llm`
can fail, and it can answer something you did not ask for, so always have a fallback. No model is
connected on your machine: `ask_llm` raises at once. To try your feature, swap it in a test:
```python
def test_my_feature(client, monkeypatch):
    from vault import ai

    monkeypatch.setattr(ai, "ask_llm", lambda prompt: '{"ids": [12]}')
    ...
```
Darbni's fake model keeps the first 8,000 characters of each prompt. Keep your prompts well under
that: a task that checks what must NOT be in a prompt fails a prompt of 8,000 characters or more.

## Where things are
| Folder / file | What it does |
|---|---|
| `vault/__init__.py` | `create_app(settings)`: settings, migrations, blueprints |
| `vault/config.py` | the default settings |
| `vault/web/public.py` | the public pages: home, article, search, section, author, tag, sitemap, about |
| `vault/web/api.py` | the partner API: `/api/articles`, `/api/articles/<id>`, `/api/search` |
| `vault/web/auth.py` | staff login and the partner key check |
| `vault/web/staff.py` | staff pages: desk, story + correction form, numbers, wire import |
| `vault/web/comments.py` | reader comments and their moderation |
| `vault/web/reports.py` | RSS feeds, the weekly newsletter, the CSV export |
| `vault/web/summaries.py` | partner summaries, started in 2025 and never finished |
| `vault/search/` | the search: `tokenize`, `indexer` (the terms table), `query_parser`, `ranking`, `snippets`, `highlight`, `pagination`, `suggest`, `api_search` (the API's own search), `related` |
| `vault/archive/` | articles, sections, authors, tags, comments, corrections, drafts |
| `vault/reports/` | most read, sitemap, stats, feeds, newsletter, exports |
| `vault/imports/` | the wire feed import and its text cleaning |
| `vault/print_edition/` | the print page `/print` |
| `vault/util/` | dates, text and form helpers |
| `vault/clock.py`, `vault/db.py`, `vault/ai.py` | the time, the database, the AI |
| `vault/templates/` | `base.html` with `_nav.html` and `_footer.html`, one template per page, `_` partials |
| `tests/` | pytest tests |
