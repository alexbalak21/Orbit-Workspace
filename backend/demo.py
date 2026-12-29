"""Demo mode: sample data, one-click sign-in, and locked account features."""
import secrets
from datetime import date, timedelta
import click
from flask import Blueprint, current_app, request
from controllers.base import body
from errors import Forbidden, NotFound
from extensions import db, now
from models import Activity, Comment, Membership, Notification, Project, ProjectMember, Task, Team, TeamMember, User, Workspace
from security import hash_password, sign_in

DOMAIN = "@orbit.demo"
BLOCKED = {"/api/v1/" + p for p in ("register", "invites", "invites/accept", "password/forgot", "password/reset")}
PEOPLE = [("Alex Morgan", "Admin"), ("Jordan Lee", "Manager"), ("Sam Rivera", "Member"), ("Taylor Kim", "Member"),
          ("Morgan Chen", "Manager"), ("Riley Patel", "Member")]
# project name -> member indexes; tasks are (title, status, priority, assignee index, days from today)
PROJECTS = {
    "Website Relaunch": ([1, 2, 3], [("Homepage wireframes", "In Progress", "High", 2, 1), ("Landing page copy", "To Do", "Medium", None, 5),
        ("Design system tokens", "Completed", "High", 3, -3), ("QA responsive navigation", "On Hold", "Urgent", 1, 7)]),
    "Mobile App v2": ([4, 5, 3], [("API authentication flow", "In Progress", "Urgent", 5, 4), ("Push notification settings", "To Do", "Medium", None, 10),
        ("App store screenshots", "To Do", "Low", 3, 14)]),
    "Customer Insights": ([1, 2], [("Interview synthesis", "In Progress", "High", 2, 6), ("Survey data cleanup", "To Do", "Medium", None, -1)]),
}

def add(model, **values):
    row = model(**values); db.session.add(row); db.session.flush()
    return row

def seed():
    if any(not u.email.endswith(DOMAIN) for u in User.query):
        raise click.ClickException("This database has real accounts. Use a separate database for the demo.")
    for table in reversed(db.metadata.sorted_tables): db.session.execute(table.delete())
    ws = add(Workspace, name="Orbit Demo")
    users = []
    for name, role in PEOPLE:
        u = add(User, name=name, email=name.split()[0].lower() + DOMAIN, password=hash_password(secrets.token_urlsafe(32)))
        add(Membership, user_id=u.id, workspace_id=ws.id, role=role); users.append(u)
    for name, ids in (("Product & Design", [1, 2, 3]), ("Engineering", [4, 5])):
        team = add(Team, workspace_id=ws.id, name=name)
        for i in ids: add(TeamMember, team_id=team.id, user_id=users[i].id)
    for name, (members, tasks) in PROJECTS.items():
        p = add(Project, workspace_id=ws.id, name=name)
        for i in members: add(ProjectMember, project_id=p.id, user_id=users[i].id)
        for title, status, priority, who, days in tasks:
            t = add(Task, workspace_id=ws.id, project_id=p.id, title=title, status=status, priority=priority,
                    description=f"Sample task for {name}.", due=date.today() + timedelta(days=days),
                    assignee_id=None if who is None else users[who].id)
            if who is not None:
                line = f"{users[who].name} is working on “{title}”"
                add(Activity, workspace_id=ws.id, project_id=p.id, actor_id=users[who].id, text=line, at=now())
                add(Comment, task_id=t.id, user_id=users[members[0]].id, text="Let me know if anything is blocking this.")
                add(Notification, workspace_id=ws.id, project_id=p.id, user_id=users[who].id, text=f"You were assigned “{title}”")
    db.session.commit()

bp = Blueprint("demo", __name__)

def accounts():
    return User.query.filter(User.email.in_([n.split()[0].lower() + DOMAIN for n, _ in PEOPLE[:4]])).order_by(User.id).all()

@bp.get("/demo")
def info():
    if not current_app.config["DEMO_MODE"]: return {"enabled": False, "accounts": []}
    return {"enabled": True, "accounts": [{"id": u.id, "name": u.name,
            "role": Membership.query.filter_by(user_id=u.id).first().role} for u in accounts()]}

@bp.post("/demo/login")
def login():
    if not current_app.config["DEMO_MODE"]: raise NotFound("Not found.")
    wanted = body().get("user_id")
    user = next((u for u in accounts() if u.id == wanted), None)
    if not user: raise NotFound("That demo account no longer exists. Reload the page.")
    sign_in(user)
    return {"ok": True}

def init_demo(app):
    app.register_blueprint(bp, url_prefix="/api/v1")

    @app.before_request
    def lock():
        if app.config["DEMO_MODE"] and request.method == "POST" and request.path in BLOCKED:
            raise Forbidden("This is turned off in the demo.")

    @app.cli.command("seed-demo")
    def seed_demo():
        """Erase the demo database and load fresh sample data."""
        if not app.config["DEMO_MODE"]: raise click.ClickException("Set DEMO_MODE=true first.")
        seed(); click.echo("Demo data loaded.")
