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
    link = admin.post("/api/v1/invites", headers=H, json=dict(email="m@x.test", role="Member")).json["link"]
    invite = dict(token=link.split("=")[1], name="M", password="y" * 12)
    assert member.post("/api/v1/invites/accept", headers=H, json=invite).status_code == 201
    assert member.post("/api/v1/invites/accept", headers=H, json=invite).status_code == 400
    assert member.post("/api/v1/projects", headers=H, json={"name": "no"}).status_code == 403
    assert member.post(f"/api/v1/tasks/{tid}/claim", headers=H).status_code == 404  # not on the project yet
    ids = [m["id"] for m in admin.get("/api/v1/bootstrap").json["members"]]
    assert admin.put(f"/api/v1/projects/{pid}/members", headers=H, json={"user_ids": ids}).status_code == 200
    assert member.post(f"/api/v1/tasks/{tid}/claim", headers=H).status_code == 200
    assert admin.post(f"/api/v1/tasks/{tid}/claim", headers=H).status_code == 409
    admin.post(f"/api/v1/tasks/{tid}/comments", headers=H, json={"text": "hi"})
    assert member.get("/api/v1/feed").json["unread"] == 1
    member.post("/api/v1/notifications/read", headers=H)
    assert member.get("/api/v1/feed").json["unread"] == 0
    admin.put(f"/api/v1/projects/{pid}/members", headers=H, json={"user_ids": []})
    assert member.get("/api/v1/feed").json["activity"] == []
    assert member.get("/api/v1/bootstrap").json["tasks"] == []
    assert admin.get("/api/v1/bootstrap").json["tasks"][0]["assignee_id"] is None
    reg(other, "o@x.test")
    assert other.patch(f"/api/v1/tasks/{tid}", headers=H, json={"title": "stolen"}).status_code == 404
    assert admin.post("/api/v1/projects", json={"name": "csrf"}).status_code == 403

    links = []
    app.logger.warning = lambda *a: links.append(a[-1])
    app.config.update(APP_ENV="development", SMTP_HOST=None)
    anon = app.test_client()
    for email in ("m@x.test", "nobody@x.test"):
        assert anon.post("/api/v1/password/forgot", headers=H, json={"email": email}).status_code == 200
    assert len(links) == 1
    reset = dict(token=links[0].split("=")[1], password="z" * 12)
    assert anon.post("/api/v1/password/reset", headers=H, json=reset).status_code == 200
    assert anon.post("/api/v1/password/reset", headers=H, json=reset).status_code == 400
    assert member.get("/api/v1/bootstrap").status_code == 401  # old session ended

    guess = {"email": "a@x.test", "password": "wrong"}
    codes = [anon.post("/api/v1/login", headers=H, json=guess).status_code for _ in range(9)]
    assert codes == [401] * 8 + [429]
