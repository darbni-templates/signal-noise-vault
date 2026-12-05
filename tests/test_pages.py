def test_home_page_lists_the_latest_stories(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Harbour Ledger archive" in response.text
    assert response.text.count('class="card"') == 10


def test_an_article_page(client):
    response = client.get("/articles/1")
    assert response.status_code == 200
    assert "Adliya gets the new bus lanes" in response.text


def test_a_draft_is_not_a_public_page(client):
    assert client.get("/articles/121").status_code == 404


def test_section_author_and_tag_pages(client):
    assert client.get("/sections/local").status_code == 200
    assert client.get("/authors/layla-hasan").status_code == 200
    assert client.get("/tags/budget").status_code == 200
    assert client.get("/sections/nowhere").status_code == 404


def test_the_lists(client):
    for path in ("/sections", "/authors", "/tags", "/about"):
        assert client.get(path).status_code == 200


def test_the_sitemap_is_xml(client):
    response = client.get("/sitemap.xml")
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/xml")
    assert "<loc>http://localhost/articles/1</loc>" in response.text
