"""Entry point of the application.

alwaysdata (Python WSGI): Application path = doc-editor/application.py:app
Run locally: python application.py
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from dotenv import load_dotenv  # noqa: E402
from werkzeug.middleware.proxy_fix import ProxyFix  # noqa: E402

load_dotenv(os.path.join(BASE_DIR, ".env"))

from app import create_app  # noqa: E402

app = create_app()
if os.getenv("TRUST_PROXY") == "true":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

application = app

if __name__ == "__main__":
    host = os.environ.get("IP", "127.0.0.1")
    port = int(os.environ.get("PORT", 5000))
    app.run(host=host, port=port)
