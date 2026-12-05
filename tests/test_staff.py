from conftest import EDITOR


def test_staff_pages_need_a_login(client):
    response = client.get("/staff/")
    assert response.status_code == 302
    assert "/staff/login" in response.headers["Location"]


def test_a_wrong_password(client):
    response = client.post("/staff/login", data={**EDITOR, "password": "nope"})
    assert response.status_code == 401


def test_the_staff_desk(staff):
    response = staff.get("/staff/")
    assert response.status_code == 200
    assert "Logged in as Maha Alawi" in response.text


def test_a_correction_changes_the_story(staff):
    response = staff.post(
        "/staff/articles/2/corrections",
        data={"body": "The corrected story.", "note": "The figure was wrong."},
    )
    assert response.status_code == 302
    assert "The corrected story." in staff.get("/articles/2").text


def test_a_correction_needs_a_note(staff):
    response = staff.post("/staff/articles/2/corrections", data={"body": "x", "note": " "})
    assert response.status_code == 400


def test_the_wire_import(staff):
    story = {
        "guid": "gw-test-1",
        "headline": "Test story",
        "body": "<p>Desert truffles sell out in Sakhir.</p>",
        "section": "gulf",
        "author": "fatima-bucheeri",
        "published_at": "2026-11-23T05:00",
    }
    first = staff.post("/staff/imports", json=[story])
    assert first.status_code == 201
    again = staff.post("/staff/imports", json=[story])
    assert again.json == {"imported": [], "skipped": ["gw-test-1"]}
