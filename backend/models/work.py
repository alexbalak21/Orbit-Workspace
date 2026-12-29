from extensions import db
from .base import fk, pk

class Project(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); name = db.Column(db.String(160), nullable=False)

class Team(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); name = db.Column(db.String(120), nullable=False)

class TeamMember(db.Model):
    id = pk(); team_id = fk("team.id"); user_id = fk("user.id")
    __table_args__ = (db.UniqueConstraint("team_id", "user_id"),)

class ProjectMember(db.Model):
    id = pk(); project_id = fk("project.id"); user_id = fk("user.id")
    __table_args__ = (db.UniqueConstraint("project_id", "user_id"),)

class Task(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); project_id = fk("project.id")
    title = db.Column(db.String(200), nullable=False); description = db.Column(db.Text, nullable=False, default="")
    status = db.Column(db.String(20), nullable=False, default="To Do")
    priority = db.Column(db.String(10), nullable=False, default="Medium")
    due = db.Column(db.Date); assignee_id = fk("user.id", nullable=True)

class Comment(db.Model):
    id = pk(); task_id = fk("task.id"); user_id = fk("user.id"); text = db.Column(db.Text, nullable=False)
