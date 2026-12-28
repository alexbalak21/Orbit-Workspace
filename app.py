import os
from datetime import date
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

class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    workspace_id = db.Column(db.ForeignKey("workspace.id"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    members = db.relationship(User, secondary="team_member")

team_member = db.Table("team_member",
    db.Column("team_id", db.ForeignKey("team.id"), primary_key=True),
    db.Column("user_id", db.ForeignKey("users.id"), primary_key=True))

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.ForeignKey("task.id"), nullable=False, index=True)
    author_id = db.Column(db.ForeignKey("users.id"), nullable=False)
    body = db.Column(db.String(2000), nullable=False)

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.ForeignKey("project.id"), nullable=False, index=True)
    text = db.Column(db.String(500), nullable=False)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.ForeignKey("users.id"), nullable=False, index=True)
    project_id = db.Column(db.ForeignKey("project.id"), nullable=False)
    text = db.Column(db.String(500), nullable=False)
    read = db.Column(db.Boolean, nullable=False, default=False)

class Archived(db.Model):  # hidden, never deleted
    kind = db.Column(db.String(10), primary_key=True)
    item_id = db.Column(db.Integer, primary_key=True)

def hidden(kind):
    return db.select(Archived.item_id).where(Archived.kind == kind)

class Milestone(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.ForeignKey("project.id"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    due = db.Column(db.Date)

class TaskPlan(db.Model):
    task_id = db.Column(db.ForeignKey("task.id"), primary_key=True)
    milestone_id = db.Column(db.ForeignKey("milestone.id"))
    parent_id = db.Column(db.ForeignKey("task.id"))
    labels = db.Column(db.JSON, nullable=False, default=list)
    depends_on = db.Column(db.JSON, nullable=False, default=list)  # task ids

def plan_of(tid):
    p = db.session.get(TaskPlan, tid)
    return {"milestone_id": p.milestone_id if p else None, "parent_id": p.parent_id if p else None,
            "labels": p.labels if p else [], "depends_on": p.depends_on if p else []}

def reaches(start, target, links):
    seen, todo = set(), list(start)
    while todo:
        x = todo.pop()
        if x == target:
            return True
        if x not in seen:
            seen.add(x)
            todo += links(x)
    return False

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.ForeignKey("project.id"), nullable=False, index=True)
    assignee_id = db.Column(db.ForeignKey("users.id"))
    title = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="To Do")
    priority = db.Column(db.String(10), nullable=False, default="Medium")
    claimable = db.Column(db.Boolean, nullable=False, default=False)
    due = db.Column(db.Date)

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
    q = Project.query.filter_by(workspace_id=g.me.workspace_id).filter(Project.id.not_in(hidden("projects")))
    if g.me.role != "admin":
        q = q.filter(Project.members.any(User.id == g.me.user_id))
    return q.order_by(Project.id)

def get_project(pid):
    return projects().filter(Project.id == pid).first() or abort(404)

def get_task(tid):
    t = db.get_or_404(Task, tid)
    if db.session.get(Archived, ("tasks", tid)):
        abort(404)
    get_project(t.project_id)
    return t

def get_team(gid):
    q = Team.query.filter_by(id=gid, workspace_id=g.me.workspace_id).filter(Team.id.not_in(hidden("teams")))
    return q.first() or abort(404)

def can_manage(p):
    return g.me.role == "admin" or (g.me.role == "manager" and p.owner_id == g.me.user_id)

def record(t, action):
    """Log activity and notify assignee and owner, in the caller's transaction."""
    p = db.session.get(Project, t.project_id)
    message = f"{db.session.get(User, g.me.user_id).name} {action}: {t.title}"
    db.session.add(Activity(project_id=p.id, text=message))
    for uid in {t.assignee_id, p.owner_id} - {None, g.me.user_id}:
        if uid in [u.id for u in p.members]:
            db.session.add(Notification(user_id=uid, project_id=p.id, text=message))

def text(data, key, limit=120):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        fail(400, f"{key} must be 1 to {limit} characters")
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
    tasks = Task.query.filter(Task.project_id.in_([p.id for p in ps]), Task.id.not_in(hidden("tasks"))).order_by(Task.id)
    names = {u.id: u.name for u in User.query.join(Membership, Membership.user_id == User.id)
             .filter(Membership.workspace_id == g.me.workspace_id)}
    return jsonify(
        me={"id": g.me.user_id, "name": names[g.me.user_id], "role": g.me.role},
        people=[{"id": i, "name": n} for i, n in names.items()],
        teams=[{"id": t.id, "name": t.name, "members": [u.id for u in t.members]}
               for t in Team.query.filter_by(workspace_id=g.me.workspace_id).filter(Team.id.not_in(hidden("teams"))).order_by(Team.id)],
        activity=[{"id": x.id, "text": x.text} for x in Activity.query.filter(
            Activity.project_id.in_([p.id for p in ps])).order_by(Activity.id.desc()).limit(20)],
        notifications=[{"id": x.id, "text": x.text} for x in Notification.query.filter(
            Notification.user_id == g.me.user_id, Notification.read.is_(False),
            Notification.project_id.in_([p.id for p in ps])).order_by(Notification.id.desc()).limit(50)],
        milestones=[{"id": m.id, "project_id": m.project_id, "name": m.name,
                     "due": m.due.isoformat() if m.due else None} for m in Milestone.query.filter(
            Milestone.project_id.in_([p.id for p in ps])).order_by(Milestone.due, Milestone.id)],
        statuses=STATUSES, priorities=PRIORITIES,
        projects=[{"id": p.id, "name": p.name, "manage": can_manage(p), "members": [u.id for u in p.members]} for p in ps],
        tasks=[{"id": t.id, "project_id": t.project_id, "title": t.title, "status": t.status,
                "priority": t.priority, "assignee_id": t.assignee_id,
                "assignee": names.get(t.assignee_id), "claimable": t.claimable,
                "due": t.due.isoformat() if t.due else None, **plan_of(t.id)} for t in tasks])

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
    try:
        due = date.fromisoformat(data["due"]) if data.get("due") else None
    except (TypeError, ValueError):
        fail(400, "Due date must be YYYY-MM-DD")
    t = Task(due=due, project_id=p.id, title=text(data, "title"), priority=priority, claimable=True)
    db.session.add(t)
    record(t, "created a task")
    db.session.commit()
    return jsonify(ok=True), 201

@app.patch("/api/tasks/<int:tid>")
@auth
def move_task(tid):
    t = get_task(tid)
    p = get_project(t.project_id)
    if not (can_manage(p) or t.assignee_id == g.me.user_id):
        fail(403, "You can only move your own tasks")
    data = request.get_json()
    if {"title", "priority", "due"} & data.keys():
        if not can_manage(p):
            fail(403, "Only the project manager or an admin edits tasks")
        if "title" in data:
            t.title = text(data, "title")
        if "priority" in data:
            if data["priority"] not in PRIORITIES:
                fail(400, "Unknown priority")
            t.priority = data["priority"]
        if "due" in data:
            try:
                t.due = date.fromisoformat(data["due"]) if data["due"] else None
            except (TypeError, ValueError):
                fail(400, "Due date must be YYYY-MM-DD")
    if "status" in data:
        if data["status"] not in STATUSES:
            fail(400, "Unknown status")
        if data["status"] == "Completed":
            for d in plan_of(t.id)["depends_on"]:
                if db.session.get(Task, d).status != "Completed" and not db.session.get(Archived, ("tasks", d)):
                    fail(409, "Complete the tasks this one depends on first")
        t.status = data["status"]
    if "assignee_id" in data:
        uid = data["assignee_id"]
        if not can_manage(p):
            fail(403, "Only the project manager or an admin assigns tasks")
        if uid is not None and uid not in [u.id for u in p.members]:
            fail(400, "Assignee must be a project member")
        t.assignee_id, t.claimable = uid, uid is None
    record(t, f"updated ({t.status})")
    db.session.commit()
    return jsonify(ok=True)

@app.post("/api/tasks/<int:tid>/claim")
@auth
def claim(tid):
    t = get_task(tid)
    # one conditional UPDATE, so two people can't both win
    won = Task.query.filter_by(id=tid, assignee_id=None, claimable=True).filter(
        Task.status != "Completed").update({"assignee_id": g.me.user_id, "claimable": False})
    if not won:
        fail(409, "This task is no longer available")
    db.session.refresh(t)
    record(t, "claimed")
    db.session.commit()
    return jsonify(ok=True)

def member_user(uid):
    m = Membership.query.filter_by(user_id=uid, workspace_id=g.me.workspace_id).first() or abort(404)
    return db.session.get(User, m.user_id)

@app.post("/api/people")
@auth
def add_person():
    if g.me.role != "admin":
        fail(403, "Only admins add people")
    data = request.get_json()
    email, password = text(data, "email").lower(), str(data.get("password", ""))
    if data.get("role") not in ("admin", "manager", "member") or len(password) < 8:
        fail(400, "Choose a role and a password of 8+ characters")
    if User.query.filter_by(email=email).first():
        fail(409, "That email is already in use")
    u = User(email=email, name=text(data, "name", 100), password=generate_password_hash(password))
    db.session.add(u)
    db.session.flush()
    db.session.add(Membership(workspace_id=g.me.workspace_id, user_id=u.id, role=data["role"]))
    db.session.commit()
    return jsonify(ok=True), 201

@app.post("/api/teams")
@auth
def add_team():
    if g.me.role != "admin":
        fail(403, "Only admins manage teams")
    db.session.add(Team(workspace_id=g.me.workspace_id, name=text(request.get_json(), "name")))
    db.session.commit()
    return jsonify(ok=True), 201

@app.post("/api/<any(teams, projects):kind>/<int:gid>/members")
@auth
def add_member(kind, gid):
    if kind == "projects":
        group = get_project(gid)
        allowed = can_manage(group)
    else:
        group = get_team(gid)
        allowed = g.me.role == "admin"
    if not allowed:
        fail(403, "You can't change these members")
    user = member_user(request.get_json().get("user_id"))
    if user not in group.members:
        group.members.append(user)
        db.session.commit()
    return jsonify(ok=True)

@app.route("/api/tasks/<int:tid>/comments", methods=["GET", "POST"])
@auth
def comments(tid):
    get_task(tid)
    if request.method == "POST":
        db.session.add(Comment(task_id=tid, author_id=g.me.user_id, body=text(request.get_json(), "body", 2000)))
        record(db.session.get(Task, tid), "commented on")
        db.session.commit()
    rows = db.session.query(Comment, User.name).join(User, User.id == Comment.author_id).filter(
        Comment.task_id == tid).order_by(Comment.id)
    return jsonify([{"id": c.id, "author": n, "body": c.body} for c, n in rows])

@app.post("/api/notifications/read")
@auth
def read_notifications():
    Notification.query.filter_by(user_id=g.me.user_id).update({"read": True})
    db.session.commit()
    return jsonify(ok=True)

def editable(kind, item_id):
    if kind == "tasks":
        ok = can_manage(get_project(get_task(item_id).project_id))
        item = db.session.get(Task, item_id)
    elif kind == "projects":
        item = get_project(item_id)
        ok = can_manage(item)
    else:
        item, ok = get_team(item_id), g.me.role == "admin"
    if not ok:
        fail(403, "You can't change this")
    return item

@app.patch("/api/<any(projects, teams):kind>/<int:item_id>")
@auth
def rename(kind, item_id):
    editable(kind, item_id).name = text(request.get_json(), "name")
    db.session.commit()
    return jsonify(ok=True)

@app.post("/api/<any(tasks, projects, teams):kind>/<int:item_id>/archive")
@auth
def archive(kind, item_id):
    item = editable(kind, item_id)
    if kind == "tasks":
        record(item, "archived")
    db.session.add(Archived(kind=kind, item_id=item_id))
    db.session.commit()
    return jsonify(ok=True)

@app.delete("/api/<any(teams, projects):kind>/<int:gid>/members/<int:uid>")
@auth
def remove_member(kind, gid, uid):
    group = editable(kind, gid)
    if kind == "projects":
        if uid == group.owner_id:
            fail(400, "The project owner can't be removed")
        Task.query.filter(Task.project_id == gid, Task.assignee_id == uid, Task.status != "Completed").update(
            {"assignee_id": None, "claimable": True})
    group.members = [u for u in group.members if u.id != uid]
    db.session.commit()
    return jsonify(ok=True)

@app.post("/api/projects/<int:pid>/milestones")
@auth
def add_milestone(pid):
    p, data = get_project(pid), request.get_json()
    if not can_manage(p):
        fail(403, "Only the project manager or an admin adds milestones")
    try:
        due = date.fromisoformat(data["due"]) if data.get("due") else None
    except (TypeError, ValueError):
        fail(400, "Due date must be YYYY-MM-DD")
    db.session.add(Milestone(project_id=pid, name=text(data, "name"), due=due))
    db.session.commit()
    return jsonify(ok=True), 201

@app.patch("/api/tasks/<int:tid>/plan")
@auth
def plan_task(tid):
    t, data = get_task(tid), request.get_json()
    if not can_manage(get_project(t.project_id)):
        fail(403, "Only the project manager or an admin plans tasks")
    def check(other):
        o = db.session.get(Task, other) if type(other) is int else None
        if not o or o.project_id != t.project_id or o.id == tid or db.session.get(Archived, ("tasks", o.id)):
            fail(400, "Choose another task in this project")
    row = db.session.get(TaskPlan, tid) or TaskPlan(task_id=tid, labels=[], depends_on=[])
    if "milestone_id" in data:
        m = data["milestone_id"]
        if m is not None and not (type(m) is int and Milestone.query.filter_by(id=m, project_id=t.project_id).first()):
            fail(400, "Unknown milestone")
        row.milestone_id = m
    if "parent_id" in data:
        parent = data["parent_id"]
        if parent is not None:
            check(parent)
            if reaches([parent], tid, lambda x: [i for i in [plan_of(x)["parent_id"]] if i]):
                fail(400, "That would make a loop of subtasks")
        row.parent_id = parent
    if "depends_on" in data:
        deps = data["depends_on"]
        if not isinstance(deps, list):
            fail(400, "depends_on must be a list")
        for d in deps:
            check(d)
        if reaches(deps, tid, lambda x: plan_of(x)["depends_on"]):
            fail(400, "That would make a dependency loop")
        row.depends_on = sorted(set(deps))
    if "labels" in data:
        labels = data["labels"]
        if not isinstance(labels, list) or not all(isinstance(x, str) and len(x) <= 30 for x in labels):
            fail(400, "Labels are short text, up to 30 characters")
        row.labels = list(dict.fromkeys(x.strip() for x in labels if x.strip()))[:10]
    db.session.add(row)
    record(t, "replanned")
    db.session.commit()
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
