from flask import request
from errors import Forbidden
from services.rate_limit_service import RateLimitService

LIMITED = {"/api/v1/" + p for p in ("login", "register", "password/forgot", "password/reset", "invites/accept")}

def register_guards(app):
    @app.before_request
    def csrf():  # cross-site pages can't set this header without a CORS grant
        if request.method not in ("GET", "HEAD", "OPTIONS") and request.headers.get("X-Orbit") != "1":
            raise Forbidden("Missing request header.")

    @app.before_request
    def limit():
        if request.method == "POST" and request.path in LIMITED:
            RateLimitService.throttle("ip", request.remote_addr, 30)
