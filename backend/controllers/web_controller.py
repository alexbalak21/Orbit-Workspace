"""Serves the built Vue app. Unknown page URLs get index.html so Vue Router can handle them."""
import os
from flask import Blueprint, current_app, send_from_directory
from errors import NotFound

bp = Blueprint("web", __name__)

@bp.get("/")
@bp.get("/<path:path>")
def index(path=""):
    if path == "api" or path.startswith("api/"):
        raise NotFound("Not found.")
    if not os.path.isfile(os.path.join(current_app.static_folder, "index.html")):
        return "Frontend not built. Run: cd frontend && npm run build", 503
    return send_from_directory(current_app.static_folder, "index.html", max_age=0)
