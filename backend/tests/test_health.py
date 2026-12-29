import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize(
    "db_up, code, status, database",
    [(True, 200, "ok", "up"), (False, 503, "degraded", "down")],
)
def test_health(monkeypatch, db_up, code, status, database):
    monkeypatch.setattr("app.api.health.database_is_up", lambda: db_up)

    response = client.get("/api/health")

    assert response.status_code == code
    assert response.json() == {"status": status, "database": database}
