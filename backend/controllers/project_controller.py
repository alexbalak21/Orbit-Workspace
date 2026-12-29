from flask import Blueprint
from dto import requests as dto
from security import current_member, login_required
from services.project_service import ProjectService
from .base import body

bp, service = Blueprint("projects", __name__), ProjectService()

@bp.post("/projects")
@login_required("Admin", "Manager")
def create_project():
    return {"id": service.create(current_member(), dto.text(body(), "name", 160)).id}, 201

@bp.put("/projects/<int:id>/members")
@login_required("Admin", "Manager")
def project_members(id):
    service.set_project_members(current_member(), id, dto.user_ids(body()))
    return {"ok": True}

@bp.post("/teams")
@login_required("Admin", "Manager")
def create_team():
    return {"id": service.create_team(current_member(), dto.text(body(), "name", 120)).id}, 201

@bp.put("/teams/<int:id>/members")
@login_required("Admin", "Manager")
def team_members(id):
    service.set_team_members(current_member(), id, dto.user_ids(body()))
    return {"ok": True}
