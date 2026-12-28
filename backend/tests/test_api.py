from app import create_app, db

H = {"X-Orbit": "1"}

def test_roles_claim_and_isolation():
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "SECRET_KEY": "t", "SESSION_COOKIE_SECURE": False})
    with app.app_context(): db.create_all()
    admin, member, other = (app.test_client() for _ in range(3))
    def reg(c, email): return c.post("/api/v1/register", headers=H, json=dict(name="A", email=email, password="x" * 12, workspace="W"))
    assert reg(admin, "a@x.test").status_code == 201
    pid = admin.post("/api/v1/projects", headers=H, json={"name": "P"}).json["id"]
    tid = admin.post("/api/v1/tasks", headers=H, json={"project_id": pid, "title": "T"}).json["id"]
    admin.post("/api/v1/members", headers=H, json=dict(name="M", email="m@x.test", password="y" * 12, role="Member"))
    member.post("/api/v1/login", headers=H, json={"email": "m@x.test", "password": "y" * 12})
    assert member.post("/api/v1/projects", headers=H, json={"name": "no"}).status_code == 403
    assert member.post(f"/api/v1/tasks/{tid}/claim", headers=H).status_code == 200
    assert admin.post(f"/api/v1/tasks/{tid}/claim", headers=H).status_code == 409
    reg(other, "o@x.test")
    assert other.patch(f"/api/v1/tasks/{tid}", headers=H, json={"title": "stolen"}).status_code == 404
    assert admin.post("/api/v1/projects", json={"name": "csrf"}).status_code == 403
