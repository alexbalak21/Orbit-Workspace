from extensions import db
from .base import fk, pk

class Hit(db.Model):
    id = pk(); key = db.Column(db.String(64), nullable=False, index=True); at = db.Column(db.DateTime, nullable=False, index=True)

class Activity(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); project_id = fk("project.id"); actor_id = fk("user.id")
    text = db.Column(db.String(300), nullable=False); at = db.Column(db.DateTime, nullable=False)

class Notification(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); project_id = fk("project.id"); user_id = fk("user.id")
    text = db.Column(db.String(300), nullable=False); read = db.Column(db.Boolean, nullable=False, default=False)
