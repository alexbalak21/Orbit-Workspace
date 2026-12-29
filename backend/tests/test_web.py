from app import create_app

def test_spa_routes(tmp_path):
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "SECRET_KEY": "t"})
    app.static_folder = str(tmp_path)
    c = app.test_client()
    assert c.get("/").status_code == 503
    (tmp_path / "index.html").write_text("orbit")
    for url in ("/", "/projects", "/projects/3", "/calendar"):
        assert c.get(url).data == b"orbit"
    assert c.get("/api/v1/nope").status_code == 404
    assert c.get("/api/v1/health").json == {"ok": True}
    assert c.get("/static/missing.js").status_code == 404
