import os
from functools import wraps
from flask import Flask, request, session, jsonify, g, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-me"),
    SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "postgresql+psycopg://orbit:orbit@localhost/orbit"),
    SESSION_COOKIE_SAMESITE="Lax",
)
db = SQLAlchemy(app)
STATUSES = ["To Do", "In Progress", "On Hold", "Completed"]
PRIORITIES = ["Low", "Medium", "High", "Urgent"]

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(255), nullable=False)

class Workspace(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

class Membership(db.Model):  # one workspace per user in step 1
    id = db.Column(db.Integer, primary_key=True)
    workspace_id = db.Column(db.ForeignKey("workspace.id"), nullable=False)
    user_id = db.Column(db.ForeignKey("users.id"), nullable=False, unique=True)
    role = db.Column(db.String(10), nullable=False)  # admin, manager, member

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    workspace_id = db.Column(db.ForeignKey("workspace.id"), nullable=False, index=True)
    owner_id = db.Column(db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    members = db.relationship(User, secondary="project_member")

project_member = db.Table("project_member",
    db.Column("project_id", db.ForeignKey("project.id"), primary_key=True),
    db.Column("user_id", db.ForeignKey("users.id"), primary_key=True))

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.ForeignKey("project.id"), nullable=False, index=True)
    assignee_id = db.Column(db.ForeignKey("users.id"))
    title = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="To Do")
    priority = db.Column(db.String(10), nullable=False, default="Medium")
    claimable = db.Column(db.Boolean, nullable=False, default=False)

def fail(code, message):
    abort(app.make_response((jsonify(error=message), code)))

@app.before_request
def require_json():  # blocks cross-site form posts (CSRF)
    if request.method in ("POST", "PATCH") and not request.is_json:
        fail(415, "Send JSON")

def auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        g.me = Membership.query.filter_by(user_id=session.get("uid")).first()
        if not g.me:
            fail(401, "Sign in first")
        return fn(*args, **kwargs)
    return wrapper

def projects():
    q = Project.query.filter_by(workspace_id=g.me.workspace_id)
    if g.me.role != "admin":
        q = q.filter(Project.members.any(User.id == g.me.user_id))
    return q.order_by(Project.id)

def get_project(pid):
    return projects().filter(Project.id == pid).first() or abort(404)

def can_manage(p):
    return g.me.role == "admin" or (g.me.role == "manager" and p.owner_id == g.me.user_id)

def text(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > 120:
        fail(400, f"{key} must be 1 to 120 characters")
    return value.strip()

@app.get("/")
def index():
    return app.send_static_file("index.html")

@app.post("/api/login")
def login():
    data = request.get_json()
    user = User.query.filter_by(email=str(data.get("email", "")).lower()).first()
    if not user or not check_password_hash(user.password, str(data.get("password", ""))):
        fail(401, "Wrong email or password")
    session.clear()
    session["uid"] = user.id
    return jsonify(ok=True)

@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)

@app.get("/api/state")
@auth
def state():
    ps = projects().all()
    tasks = Task.query.filter(Task.project_id.in_([p.id for p in ps])).order_by(Task.id)
    names = {u.id: u.name for u in User.query.join(Membership, Membership.user_id == User.id)
             .filter(Membership.workspace_id == g.me.workspace_id)}
    return jsonify(
        me={"id": g.me.user_id, "name": names[g.me.user_id], "role": g.me.role},
        statuses=STATUSES, priorities=PRIORITIES,
        projects=[{"id": p.id, "name": p.name, "manage": can_manage(p)} for p in ps],
        tasks=[{"id": t.id, "project_id": t.project_id, "title": t.title, "status": t.status,
                "priority": t.priority, "assignee_id": t.assignee_id,
                "assignee": names.get(t.assignee_id), "claimable": t.claimable} for t in tasks])

@app.post("/api/projects")
@auth
def create_project():
    if g.me.role == "member":
        fail(403, "Only admins and managers create projects")
    p = Project(workspace_id=g.me.workspace_id, owner_id=g.me.user_id,
                name=text(request.get_json(), "name"),
                members=[db.session.get(User, g.me.user_id)])
    db.session.add(p)
    db.session.commit()
    return jsonify(id=p.id), 201

@app.post("/api/projects/<int:pid>/tasks")
@auth
def create_task(pid):
    p, data = get_project(pid), request.get_json()
    if not can_manage(p):
        fail(403, "Only the project manager or an admin adds tasks")
    priority = data.get("priority", "Medium")
    if priority not in PRIORITIES:
        fail(400, "Unknown priority")
    db.session.add(Task(project_id=p.id, title=text(data, "title"), priority=priority, claimable=True))
    db.session.commit()
    return jsonify(ok=True), 201

@app.patch("/api/tasks/<int:tid>")
@auth
def move_task(tid):
    t = db.get_or_404(Task, tid)
    p = get_project(t.project_id)
    if not (can_manage(p) or t.assignee_id == g.me.user_id):
        fail(403, "You can only move your own tasks")
    status = request.get_json().get("status")
    if status not in STATUSES:
        fail(400, "Unknown status")
    t.status = status
    db.session.commit()
    return jsonify(ok=True)

@app.post("/api/tasks/<int:tid>/claim")
@auth
def claim(tid):
    t = db.get_or_404(Task, tid)
    get_project(t.project_id)
    # one conditional UPDATE, so two people can't both win
    won = Task.query.filter_by(id=tid, assignee_id=None, claimable=True).filter(
        Task.status != "Completed").update({"assignee_id": g.me.user_id, "claimable": False})
    db.session.commit()
    if not won:
        fail(409, "This task is no longer available")
    return jsonify(ok=True)

@app.cli.command("seed")
def seed():
    db.create_all()
    if User.query.first():
        return print("Already seeded")
    ws = Workspace(name="Orbit")
    users = [User(email=f"{n.lower()}@example.com", name=n, password=generate_password_hash("orbit-demo"))
             for n in ("Alex", "Maya", "Sam")]
    db.session.add_all([ws, *users])
    db.session.flush()
    db.session.add_all(Membership(workspace_id=ws.id, user_id=u.id, role=r)
                       for u, r in zip(users, ("admin", "manager", "member")))
    p = Project(workspace_id=ws.id, owner_id=users[1].id, name="Website redesign", members=users)
    db.session.add(p)
    db.session.flush()
    db.session.add_all([Task(project_id=p.id, title="Draft sitemap", claimable=True),
                        Task(project_id=p.id, title="Review brand colors", assignee_id=users[2].id, priority="High")])
    db.session.commit()
    print("Seeded")
