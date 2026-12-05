from datetime import date

from vault.reports import newsletter
from vault.search import suggest


def test_a_section_feed(client):
    response = client.get("/feeds/sport.xml")
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/rss+xml")
    assert response.text.count("<item>") == 17


def test_a_feed_never_shows_drafts(client):
    assert "<item>" not in client.get("/feeds/opinion.xml").text


def test_the_newsletter_week_starts_on_sunday():
    assert newsletter.week_of(date(2026, 11, 24)) == (date(2026, 11, 22), date(2026, 11, 28))


def test_the_newsletter_page(staff, client):
    client.get("/articles/5")
    response = staff.get("/staff/newsletter?day=2026-11-24&format=text")
    assert response.status_code == 200
    assert response.text.startswith("Harbour Ledger: the week of 22 November 2026")


def test_the_csv_export(staff):
    response = staff.get("/staff/exports/articles.csv?month=2026-11")
    assert response.status_code == 200
    assert response.text.startswith("id,published_at,section,author,status,headline")
    assert staff.get("/staff/exports/articles.csv?month=11-2026").status_code == 400


def test_edit_distance():
    assert suggest.distance("budget", "budgte") == 2
    assert suggest.distance("budget", "budget") == 0


def test_did_you_mean(client):
    assert "Did you mean" in client.get("/search?q=budgte").text
