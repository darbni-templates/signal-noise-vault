from vault.print_edition import layout


def test_the_print_page(client):
    response = client.get("/print?day=2026-11-23")
    assert response.status_code == 200
    assert "print edition" in response.text


def test_stories_spread_over_three_columns():
    stories = [{"headline": f"Story {i}", "body": "word " * (20 * i)} for i in range(1, 7)]
    page = layout.front_page(stories)
    assert page["lead"]["headline"] == "Story 6"
    assert sum(len(column) for column in page["columns"]) == 5
