from extensions import db
from .base import fk, pk

class User(db.Model):
    id = pk(); name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    session_version = db.Column(db.Integer, nullable=False, default=0, server_default="0")

class Workspace(db.Model):
    id = pk(); name = db.Column(db.String(120), nullable=False)

class Membership(db.Model):
    id = pk(); user_id = fk("user.id"); workspace_id = fk("workspace.id"); role = db.Column(db.String(10), nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "workspace_id"),)

class Token(db.Model):
    id = pk(); kind = db.Column(db.String(10), nullable=False); email = db.Column(db.String(254), nullable=False, index=True)
    workspace_id = fk("workspace.id", nullable=True); role = db.Column(db.String(10))
    digest = db.Column(db.String(64), nullable=False, unique=True); expires = db.Column(db.DateTime, nullable=False)
