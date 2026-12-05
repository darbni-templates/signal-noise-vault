def test_a_comment_waits_for_a_moderator(client):
    response = client.post("/articles/3/comments", data={"name": "Nadia", "text": "Great story."})
    assert response.status_code == 303
    page = client.get("/articles/3").text
    assert "will appear once our moderators" in page
    assert "Great story." not in page


def test_an_approved_comment_is_shown(client, staff):
    client.post("/articles/3/comments", data={"name": "Nadia", "text": "Great story."})
    assert staff.post("/staff/comments/1/approve").status_code == 302
    assert "Great story." in client.get("/articles/3").text


def test_a_comment_needs_a_name(client):
    client.post("/articles/3/comments", data={"name": " ", "text": "Hello"})
    assert "Your name is missing." in client.get("/articles/3").text


def test_no_comments_on_a_draft(client):
    assert client.post("/articles/121/comments", data={"name": "A", "text": "B"}).status_code == 404


def test_the_moderation_queue_flags_advertising(staff):
    staff.post("/articles/3/comments", data={"name": "Shop", "text": "Visit www.example.com"})
    assert "looks like advertising" in staff.get("/staff/comments").text
