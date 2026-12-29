from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException
import config as settings
import models  # noqa: F401  (models register tables)
from controllers import register_controllers
from demo import init_demo
from errors import AppError
from extensions import db, migrate
from security.guards import register_guards

def create_app(config=None):
    app = Flask(__name__)
    app.config.update(settings.load()); app.config.update(config or {})
    if not app.config["SECRET_KEY"] or not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("Set SECRET_KEY, DB_URL, DB_NAME and DB_USER (see .env.example).")
    db.init_app(app); migrate.init_app(app, db)
    register_guards(app); register_controllers(app); init_demo(app)
    app.register_error_handler(AppError, lambda e: (jsonify(error=e.message), e.code))
    app.register_error_handler(HTTPException, lambda e: (jsonify(error=e.description), e.code))
    return app
