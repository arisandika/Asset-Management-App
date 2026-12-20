def test_health_and_db_connection(client):
    res = client.post("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert body["data"]["database"] == "connected"


def test_not_found_uses_standard_error_format(client):
    res = client.post("/api/route-yang-tidak-ada")
    assert res.status_code == 404
    body = res.json()
    assert body["success"] is False
    assert "errors" in body


def test_get_method_rejected(client):
    # API convention: POST-only
    res = client.get("/api/health")
    assert res.status_code == 405
    assert res.json()["success"] is False