def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_seed_cards_exist(client):
    response = client.get("/api/cards")
    assert response.status_code == 200
    assert len(response.json()) >= 5
    assert response.json()[0]["front"]


def test_create_update_and_delete_card(client):
    created = client.post("/api/cards", json={"front": "山", "back": "mountain"})
    assert created.status_code == 201
    card = created.json()
    card_id = card["id"]
    assert card["front"] == "山"

    updated = client.put(
        f"/api/cards/{card_id}", json={"front": "川", "back": "river"}
    )
    assert updated.status_code == 200
    assert updated.json()["back"] == "river"

    deleted = client.delete(f"/api/cards/{card_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/cards/{card_id}").status_code == 404


def test_search_cards(client):
    response = client.get("/api/cards", params={"search": "hello"})
    assert response.status_code == 200
    assert any(card["front"] == "こんにちは" for card in response.json())


def test_validation_and_missing_card(client):
    assert client.post("/api/cards", json={"front": " ", "back": "blank"}).status_code == 422
    assert client.get("/api/cards/99999").status_code == 404


def test_study_flow(client):
    cards = client.get("/api/cards").json()
    card = next(item for item in cards if item["front"] == "こんにちは")

    next_response = client.get("/api/study/next")
    assert next_response.status_code == 200
    assert "front" in next_response.json()
    assert "back" not in next_response.json()

    correct = client.post(
        "/api/study/check",
        json={"card_id": card["id"], "answer": "HELLO"},
    )
    assert correct.status_code == 200
    assert correct.json()["correct"] is True

    incorrect = client.post(
        "/api/study/check",
        json={"card_id": card["id"], "answer": "goodbye"},
    )
    assert incorrect.json()["correct"] is False
    assert incorrect.json()["expected"] == "hello"
