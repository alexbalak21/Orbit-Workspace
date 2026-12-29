from flask import Blueprint, request
from dto import requests as dto
from security import current_member, login_required, sign_in, sign_out
from services.auth_service import AuthService
from .base import body

bp, service = Blueprint("auth", __name__), AuthService()

@bp.post("/register")
def register():
    sign_in(service.register(dto.RegisterRequest.parse(body())))
    return {"ok": True}, 201

@bp.post("/login")
def login():
    d = body()
    sign_in(service.login(str(d.get("email", "")).strip().lower(), str(d.get("password", "")), request.remote_addr))
    return {"ok": True}

@bp.post("/logout")
def logout():
    sign_out()
    return {"ok": True}

@bp.post("/invites")
@login_required("Admin")
def invite():
    d = body()
    return {"link": service.invite(current_member().workspace_id, dto.email(d), dto.role(d))}, 201

@bp.post("/invites/accept")
def accept():
    d = body()
    sign_in(service.accept(d.get("token"), dto.text(d, "name", 120), dto.password(d)))
    return {"ok": True}, 201

@bp.post("/password/forgot")
def forgot():
    service.forgot(dto.email(body()))
    return {"ok": True}

@bp.post("/password/reset")
def reset():
    d = body()
    service.reset(d.get("token"), dto.password(d))
    sign_out()
    return {"ok": True}
