import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def client(tmp_path):
    database_path = tmp_path / "test.db"
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path}",
        "RATELIMIT_ENABLED": False,
    })

    with app.test_client() as test_client:
        yield test_client

    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_task_crud(client):
    created = client.post(
        "/api/tasks",
        json={"title": "Prepare dependency scan", "description": "Run Trivy"},
    )
    assert created.status_code == 201
    task_id = created.json["id"]

    fetched = client.get(f"/api/tasks/{task_id}")
    assert fetched.status_code == 200
    assert fetched.json["title"] == "Prepare dependency scan"

    updated = client.put(f"/api/tasks/{task_id}", json={"completed": True})
    assert updated.status_code == 200
    assert updated.json["completed"] is True

    deleted = client.delete(f"/api/tasks/{task_id}")
    assert deleted.status_code == 204


def test_create_task_requires_title(client):
    response = client.post("/api/tasks", json={"description": "No title"})
    assert response.status_code == 400
    assert response.json["error"] == "Validation failed"
