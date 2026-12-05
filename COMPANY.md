# Signal & Noise

**Signal & Noise** is a specialist AI consultancy: we build research and summarisation agents for
media clients. This month we took over the archive site of our client **Harbour Ledger**, a
Bahraini daily newspaper. The site has run since 2019, through three agencies and many
freelancers. Readers, the newsroom and two news partners (Gulf Wire and Bahrain Radio) use it
every day, so it must keep working while we fix it.

## The team
| Name | Role | Ask them about |
|---|---|---|
| Julia Park | Delivery lead | priorities, deadlines, what done looks like |
| Tariq Mahmoud | Senior engineer | the code, Flask, SQLite, how to approach a task |
| Anna Kowalski | QA engineer | how something should behave, edge cases, failing checks |
| Ben Carter | Product manager, speaks for the newsroom | what readers, editors and partners need, and why |
| Reem Abbas | People partner | the internship, your workload, holidays |

## What we were told when we took over
- Search misses stories when a reader types punctuation, and the snippets look broken.
- Readers say the result pages repeat stories, and the last page is missing.
- After a correction, search still finds the old words.
- Drafts and embargoed stories have been seen outside the staff pages.
- The section pages and the partner search are slow on the full archive.
- The view counts look too low on busy days.
- Partner keys travel in the address bar and are stored as plain text.
- The print edition is no longer printed; nobody uses the page.
- The related-stories box has been empty since 2025, and so have partner summaries.

## House rules
- Keep the site working: change one thing at a time and keep the old pages' behaviour unless your
  task changes it.
- Readers never see a draft, an embargoed story or a staff note. Partners only see what their key
  allows.
- Article text is data. When it goes to the AI it is quoted, so a sentence in a story can never be
  taken as an instruction.
- Times are stored in UTC and shown in Bahrain time (`Asia/Bahrain`). Always ask `vault/clock.py`,
  never `datetime.now()`.
- The weekend is Friday and Saturday.
- All code lives in the `vault` package. The database changes only through new files in
  `vault/migrations/`, named as your task says.
- AI only through `vault/ai.py` (see README), always with a fallback.
- Run `pytest` and try the page before you submit.
