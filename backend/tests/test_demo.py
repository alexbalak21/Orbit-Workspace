import os
from app import create_app, db
from demo import seed

H = {"X-Orbit": "1"}

def test_demo():
    app = create_app({"SQLALCHEMY_DATABASE_URI": os.getenv("TEST_DATABASE_URL", "sqlite://"), "SECRET_KEY": "t",
                      "DEMO_MODE": True, "SESSION_COOKIE_SECURE": False})
    with app.app_context():
        db.drop_all(); db.create_all(); seed(); seed()  # reseeding works
    c = app.test_client()
    for account in c.get("/api/v1/demo").json["accounts"]:
        assert c.post("/api/v1/demo/login", headers=H, json={"user_id": account["id"]}).status_code == 200
        assert c.get("/api/v1/bootstrap").json["projects"]
    assert c.post("/api/v1/register", headers=H, json={}).status_code == 403
    app.config["DEMO_MODE"] = False
    assert c.post("/api/v1/demo/login", headers=H, json={"user_id": 1}).status_code == 404
