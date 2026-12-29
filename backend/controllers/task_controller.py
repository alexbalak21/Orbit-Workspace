from flask import Blueprint, jsonify, request
from dto import requests as dto, responses
from security import current_member, login_required
from services.task_service import TaskService
from .base import body

bp, service = Blueprint("tasks", __name__), TaskService()

@bp.post("/tasks")
@login_required("Admin", "Manager")
def create():
    d = body()
    return responses.task(service.create(current_member(), d.get("project_id"), dto.TaskChanges.parse(d))), 201

@bp.patch("/tasks/<int:id>")
@login_required()
def update(id):
    return responses.task(service.update(current_member(), id, dto.TaskChanges.parse(body())))

@bp.delete("/tasks/<int:id>")
@login_required("Admin", "Manager")
def delete(id):
    service.delete(current_member(), id)
    return {"ok": True}

@bp.post("/tasks/<int:id>/claim")
@login_required()
def claim(id):
    service.claim(current_member(), id)
    return {"ok": True}

@bp.route("/tasks/<int:id>/comments", methods=["GET", "POST"])
@login_required()
def comments(id):
    if request.method == "POST": service.comment(current_member(), id, dto.text(body(), "text", 2000))
    return jsonify([responses.comment(c) for c in service.comments(current_member(), id)])
