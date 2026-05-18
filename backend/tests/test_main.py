def test_health_endpoint_returns_ok(client) -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "pm-backend"}


def test_root_serves_static_html_that_calls_health_api(client) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Project Management MVP" in response.text or "Kanban Studio" in response.text


def test_unknown_api_route_returns_not_found(client) -> None:
    response = client.get("/api/missing")

    assert response.status_code == 404


def test_ai_connectivity_requires_api_key(client, monkeypatch) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_KEY", raising=False)

    response = client.post("/api/ai/connectivity")

    assert response.status_code == 503
    assert response.json()["detail"] == "OPENROUTER_API_KEY is not configured."


def test_ai_connectivity_returns_answer(client, monkeypatch) -> None:
    monkeypatch.setattr("app.main.run_connectivity_check", lambda: "4")

    response = client.post("/api/ai/connectivity")

    assert response.status_code == 200
    assert response.json() == {"answer": "4"}
