import os
os.environ["DATABASE_URL"] = "sqlite://"  # in-memory; does not cover PostgreSQL behavior
import pytest
from app import app, db

@pytest.fixture
def login():
    with app.app_context():
        db.drop_all()
    app.test_cli_runner().invoke(args=["seed"])
    def make(name):
        c = app.test_client()
        assert c.post("/api/login", json={"email": f"{name}@example.com", "password": "orbit-demo"}).status_code == 200
        return c
    return make

def test_claim_once(login):
    sam, alex = login("sam"), login("alex")
    assert sam.post("/api/tasks/1/claim", json={}).status_code == 200
    assert alex.post("/api/tasks/1/claim", json={}).status_code == 409
    assert login("maya").get("/api/state").json["notifications"]

def test_permissions(login):
    sam = login("sam")
    assert sam.post("/api/projects", json={"name": "X"}).status_code == 403
    assert sam.patch("/api/tasks/1", json={"status": "Completed"}).status_code == 403
    assert app.test_client().get("/api/state").status_code == 401

def test_private_project(login):
    alex = login("alex")
    pid = alex.post("/api/projects", json={"name": "Secret"}).json["id"]
    assert alex.post(f"/api/projects/{pid}/tasks", json={"title": "Hidden", "due": "2027-01-05"}).status_code == 201
    sam = login("sam")
    assert "Hidden" not in sam.get("/api/state").get_data(as_text=True)
    assert sam.get("/api/tasks/3/comments").status_code == 404

def test_comment(login):
    r = login("sam").post("/api/tasks/2/comments", json={"body": "Done soon"})
    assert r.json[0]["body"] == "Done soon"

def test_archive_and_remove(login):
    sam, maya = login("sam"), login("maya")
    assert sam.post("/api/tasks/1/archive", json={}).status_code == 403
    assert maya.post("/api/tasks/1/archive", json={}).status_code == 200
    assert sam.post("/api/tasks/1/claim", json={}).status_code == 404
    assert maya.delete("/api/projects/1/members/3").status_code == 200
    assert sam.get("/api/state").json["projects"] == []
    assert sam.get("/api/tasks/2/comments").status_code == 404

def test_dependencies(login):
    maya = login("maya")
    assert maya.patch("/api/tasks/1/plan", json={"depends_on": [2], "labels": ["web"]}).status_code == 200
    assert maya.patch("/api/tasks/2/plan", json={"depends_on": [1]}).status_code == 400
    assert maya.patch("/api/tasks/1", json={"status": "Completed"}).status_code == 409
    assert maya.patch("/api/tasks/2", json={"status": "Completed"}).status_code == 200
    assert maya.patch("/api/tasks/1", json={"status": "Completed"}).status_code == 200
    assert login("sam").patch("/api/tasks/1/plan", json={"labels": []}).status_code == 403
