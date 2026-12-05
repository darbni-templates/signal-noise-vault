from conftest import GULF_WIRE


def test_the_api_needs_a_key(client):
    assert client.get("/api/articles").status_code == 401
    assert client.get("/api/articles?key=wrong").status_code == 401


def test_the_article_list(client):
    response = client.get(f"/api/articles?key={GULF_WIRE}")
    assert response.status_code == 200
    assert len(response.json["articles"]) == 50


def test_one_article(client):
    response = client.get(f"/api/articles/1?key={GULF_WIRE}")
    assert response.json["id"] == 1
    assert client.get(f"/api/articles/999?key={GULF_WIRE}").status_code == 404


def test_search_in_the_api(client):
    response = client.get(f"/api/search?q=budget&key={GULF_WIRE}")
    assert response.status_code == 200
    assert response.json["total"] > 0
    assert client.get(f"/api/search?q=&key={GULF_WIRE}").status_code == 400
