"""WSGI entry point, e.g. gunicorn wsgi:app"""
import os
from dotenv import load_dotenv
from werkzeug.middleware.proxy_fix import ProxyFix

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
from app import create_app

app = create_app()
if os.getenv("TRUST_PROXY") == "true":  # only behind exactly one reverse proxy
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
