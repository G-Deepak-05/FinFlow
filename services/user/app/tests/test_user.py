def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_list_users(client):
    resp = client.get("/api/v1/user/")
    assert resp.status_code == 200
    assert resp.json() == []

def test_create_user(client):
    payload = {"name": "Alice"}
    resp = client.post("/api/v1/user/", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 1
    assert data["name"] == "Alice"
