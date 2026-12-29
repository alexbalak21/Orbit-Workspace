import hashlib, secrets
from datetime import timedelta
from flask import current_app
from errors import AppError, Conflict, Unauthorized
from extensions import db, now
from repositories import memberships, tokens, users, workspaces
from security.passwords import hash_password, verify_password
from .mail_service import MailService
from .rate_limit_service import RateLimitService

def _digest(raw): return hashlib.sha256(str(raw).encode()).hexdigest()

class AuthService:
    def _free(self, email):
        if users.first(email=email): raise Conflict("That email is already registered.")

    def _create(self, name, email, password, workspace_id, role):
        user = users.add(name=name, email=email, password=hash_password(password))
        memberships.add(user_id=user.id, workspace_id=workspace_id, role=role)
        db.session.commit()
        return user

    def register(self, r):
        self._free(r.email)
        return self._create(r.name, r.email, r.password, workspaces.add(name=r.workspace).id, "Admin")

    def login(self, email, password, address):
        RateLimitService.throttle("login", f"{email}|{address}", 8)
        user = users.first(email=email)
        if not user or not verify_password(user.password, password): raise Unauthorized("Wrong email or password.")
        return user

    def _issue(self, kind, email, hours, **extra):
        tokens.delete(kind=kind, email=email, workspace_id=extra.get("workspace_id"))
        raw = secrets.token_urlsafe(32)
        tokens.add(kind=kind, email=email, digest=_digest(raw), expires=now() + timedelta(hours=hours), **extra)
        db.session.commit()
        return f'{current_app.config["FRONTEND_ORIGIN"]}/#{kind}={raw}'

    def _redeem(self, kind, raw):  # deleting makes the link single-use
        t = tokens.first(kind=kind, digest=_digest(raw))
        if not t or t.expires < now() or not tokens.delete(id=t.id):
            raise AppError("This link is invalid or has expired. Ask for a new one.")
        return t

    def invite(self, workspace_id, email, role):
        self._free(email)
        link = self._issue("invite", email, 72, workspace_id=workspace_id, role=role)
        MailService.send(email, "Your Orbit invitation", link)
        return link

    def accept(self, token, name, password):
        t = self._redeem("invite", token)
        self._free(t.email)
        return self._create(name, t.email, password, t.workspace_id, t.role)

    def forgot(self, email):
        if RateLimitService.allowed("forgot", email, 3) and users.first(email=email):
            MailService.send(email, "Reset your Orbit password", self._issue("reset", email, 1))

    def reset(self, token, password):
        user = users.require(email=self._redeem("reset", token).email)
        user.password = hash_password(password); user.session_version += 1
        db.session.commit()
