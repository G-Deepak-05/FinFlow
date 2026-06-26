def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_list_workspace(client):
    resp = client.get("/api/v1/workspace/")
    assert resp.status_code == 200
    assert resp.json() == []

def test_create_workspace(client):
    payload = {"name": "MyWorkspace"}
    resp = client.post("/api/v1/workspace/", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 1
    assert data["name"] == "MyWorkspace"

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
