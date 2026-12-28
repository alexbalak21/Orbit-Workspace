import os
from app import create_app, db

H = {"X-Orbit": "1"}

def test_roles_claim_and_isolation():
    app = create_app({"SQLALCHEMY_DATABASE_URI": os.getenv("TEST_DATABASE_URL", "sqlite://"), "SECRET_KEY": "t", "SESSION_COOKIE_SECURE": False})
    with app.app_context(): db.drop_all(); db.create_all()
    admin, member, other = (app.test_client() for _ in range(3))
    def reg(c, email): return c.post("/api/v1/register", headers=H, json=dict(name="A", email=email, password="x" * 12, workspace="W"))
    assert reg(admin, "a@x.test").status_code == 201
    pid = admin.post("/api/v1/projects", headers=H, json={"name": "P"}).json["id"]
    tid = admin.post("/api/v1/tasks", headers=H, json={"project_id": pid, "title": "T"}).json["id"]
    admin.post("/api/v1/members", headers=H, json=dict(name="M", email="m@x.test", password="y" * 12, role="Member"))
    member.post("/api/v1/login", headers=H, json={"email": "m@x.test", "password": "y" * 12})
    assert member.post("/api/v1/projects", headers=H, json={"name": "no"}).status_code == 403
    assert member.post(f"/api/v1/tasks/{tid}/claim", headers=H).status_code == 404  # not on the project yet
    ids = [m["id"] for m in admin.get("/api/v1/bootstrap").json["members"]]
    assert admin.put(f"/api/v1/projects/{pid}/members", headers=H, json={"user_ids": ids}).status_code == 200
    assert member.post(f"/api/v1/tasks/{tid}/claim", headers=H).status_code == 200
    assert admin.post(f"/api/v1/tasks/{tid}/claim", headers=H).status_code == 409
    admin.put(f"/api/v1/projects/{pid}/members", headers=H, json={"user_ids": []})
    assert member.get("/api/v1/bootstrap").json["tasks"] == []
    assert admin.get("/api/v1/bootstrap").json["tasks"][0]["assignee_id"] is None
    reg(other, "o@x.test")
    assert other.patch(f"/api/v1/tasks/{tid}", headers=H, json={"title": "stolen"}).status_code == 404
    assert admin.post("/api/v1/projects", json={"name": "csrf"}).status_code == 403
