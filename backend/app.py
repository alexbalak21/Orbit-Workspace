import hashlib, os, secrets, smtplib
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from functools import wraps
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from flask import Flask, abort, current_app, g, jsonify, request, session
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from werkzeug.exceptions import HTTPException

db = SQLAlchemy()
ph = PasswordHasher()
ROLES = ("Admin", "Manager", "Member")
STATUSES = ("To Do", "In Progress", "On Hold", "Completed")
PRIORITIES = ("Low", "Medium", "High", "Urgent")

def pk(): return db.Column(db.Integer, primary_key=True)
def fk(t, **kw): return db.Column(db.ForeignKey(t), index=True, **{"nullable": False, **kw})

class User(db.Model):
    id = pk(); name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    session_version = db.Column(db.Integer, nullable=False, default=0, server_default="0")

class Token(db.Model):  # single-use invite and reset links; only the hash is stored
    id = pk(); kind = db.Column(db.String(10), nullable=False); email = db.Column(db.String(254), nullable=False, index=True)
    workspace_id = fk("workspace.id", nullable=True); role = db.Column(db.String(10))
    digest = db.Column(db.String(64), nullable=False, unique=True); expires = db.Column(db.DateTime, nullable=False)

class Workspace(db.Model):
    id = pk(); name = db.Column(db.String(120), nullable=False)

class Membership(db.Model):
    id = pk(); user_id = fk("user.id"); workspace_id = fk("workspace.id"); role = db.Column(db.String(10), nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "workspace_id"),)

class Project(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); name = db.Column(db.String(160), nullable=False)

class Task(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); project_id = fk("project.id")
    title = db.Column(db.String(200), nullable=False); description = db.Column(db.Text, nullable=False, default="")
    status = db.Column(db.String(20), nullable=False, default="To Do")
    priority = db.Column(db.String(10), nullable=False, default="Medium")
    due = db.Column(db.Date); assignee_id = fk("user.id", nullable=True)

class Comment(db.Model):
    id = pk(); task_id = fk("task.id"); user_id = fk("user.id"); text = db.Column(db.Text, nullable=False)

class Team(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); name = db.Column(db.String(120), nullable=False)

class TeamMember(db.Model):
    id = pk(); team_id = fk("team.id"); user_id = fk("user.id")
    __table_args__ = (db.UniqueConstraint("team_id", "user_id"),)

class ProjectMember(db.Model):
    id = pk(); project_id = fk("project.id"); user_id = fk("user.id")
    __table_args__ = (db.UniqueConstraint("project_id", "user_id"),)

def visible_projects():
    q = Project.query.filter_by(workspace_id=g.ws)
    if g.m.role == "Admin": return q
    return q.filter(Project.id.in_(db.session.query(ProjectMember.project_id).filter_by(user_id=g.m.user_id)))

def project_or_404(id):
    return visible_projects().filter(Project.id == id).first_or_404()

def task_or_404(id):
    t = scoped(Task, id); project_or_404(t.project_id); return t

def member_ids(model, **key):
    return [r.user_id for r in model.query.filter_by(**key).order_by(model.user_id)]

def set_members(model, key, value):
    ids = body().get("user_ids")
    if not isinstance(ids, list) or not all(type(i) is int for i in ids): abort(400, "Send user_ids as a list.")
    ids = set(ids)
    if Membership.query.filter(Membership.workspace_id == g.ws, Membership.user_id.in_(ids)).count() != len(ids):
        abort(400, "Someone on that list isn't in this workspace.")
    model.query.filter_by(**{key: value}).delete()
    db.session.add_all(model(**{key: value}, user_id=i) for i in ids)
    return ids

class Hit(db.Model):  # rate limit counter, shared by all server processes
    id = pk(); key = db.Column(db.String(64), nullable=False, index=True); at = db.Column(db.DateTime, nullable=False, index=True)

class Activity(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); project_id = fk("project.id"); actor_id = fk("user.id")
    text = db.Column(db.String(300), nullable=False); at = db.Column(db.DateTime, nullable=False)

class Notification(db.Model):
    id = pk(); workspace_id = fk("workspace.id"); project_id = fk("project.id"); user_id = fk("user.id")
    text = db.Column(db.String(300), nullable=False); read = db.Column(db.Boolean, nullable=False, default=False)

def allowed(name, value, limit, minutes=15):
    key, cutoff = digest(f"{name}:{value}"), now() - timedelta(minutes=minutes)
    Hit.query.filter(Hit.at < cutoff).delete()
    ok = Hit.query.filter_by(key=key).count() < limit
    if ok: db.session.add(Hit(key=key, at=now()))
    db.session.commit()
    return ok

def throttle(name, value, limit):
    if not allowed(name, value, limit): abort(429, "Too many attempts. Wait 15 minutes and try again.")

def record(project_id, what, *notify):  # caller commits, so the log and the change save together
    who = db.session.get(User, g.m.user_id).name
    line = f"{who} {what}"[:300]
    db.session.add(Activity(workspace_id=g.ws, project_id=project_id, actor_id=g.m.user_id, text=line, at=now()))
    for uid in set(notify) - {None, g.m.user_id}:
        db.session.add(Notification(workspace_id=g.ws, project_id=project_id, user_id=uid, text=line))

def now(): return datetime.now(timezone.utc).replace(tzinfo=None)
def digest(raw): return hashlib.sha256(str(raw).encode()).hexdigest()

def issue(kind, email, hours, **extra):
    Token.query.filter_by(kind=kind, email=email, workspace_id=extra.get("workspace_id")).delete()
    raw = secrets.token_urlsafe(32)
    db.session.add(Token(kind=kind, email=email, digest=digest(raw), expires=now() + timedelta(hours=hours), **extra))
    db.session.commit()
    return f'{current_app.config["FRONTEND_ORIGIN"]}/#{kind}={raw}'

def redeem(kind, raw):  # deleting is what makes the link single-use; caller commits
    t = Token.query.filter_by(kind=kind, digest=digest(raw)).first()
    if not t or t.expires < now() or not Token.query.filter_by(id=t.id).delete():
        abort(400, "This link is invalid or has expired. Ask for a new one.")
    return t

def send(to, subject, link):
    c = current_app.config
    if c["SMTP_HOST"]:
        msg = EmailMessage(); msg["From"], msg["To"], msg["Subject"] = c["MAIL_FROM"], to, subject; msg.set_content(link)
        try:
            with smtplib.SMTP(c["SMTP_HOST"], c["SMTP_PORT"], timeout=10) as s:
                s.starttls()
                if c["SMTP_USER"]: s.login(c["SMTP_USER"], c["SMTP_PASSWORD"])
                s.send_message(msg)
        except (OSError, smtplib.SMTPException): current_app.logger.exception("Email failed")
    elif c["APP_ENV"] == "development":
        current_app.logger.warning("%s for %s: %s", subject, to, link)
    else:
        current_app.logger.error("Email is not configured; nothing was sent.")

def sign_in(u):
    session.clear(); session["uid"], session["v"] = u.id, u.session_version

def task_json(t):
    return dict(id=t.id, project_id=t.project_id, title=t.title, description=t.description, status=t.status,
                priority=t.priority, due=t.due and t.due.isoformat(), assignee_id=t.assignee_id)

def body(): 
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else abort(400, "Send a JSON object.")

def text(data, key, limit=200):
    v = data.get(key)
    if not isinstance(v, str) or not v.strip() or len(v.strip()) > limit: abort(400, f"Enter a valid {key}.")
    return v.strip()

def password(data):
    v = data.get("password")
    if not isinstance(v, str) or not 10 <= len(v) <= 200: abort(400, "Password needs 10 to 200 characters.")
    return ph.hash(v)

def auth(*roles):
    def deco(f):
        @wraps(f)
        def inner(*a, **kw):
            m = Membership.query.filter_by(user_id=session.get("uid")).first()
            if not m or db.session.get(User, m.user_id).session_version != session.get("v"): abort(401, "Sign in first.")
            if roles and m.role not in roles: abort(403, "Your role can't do that.")
            g.m, g.ws = m, m.workspace_id
            return f(*a, **kw)
        return inner
    return deco

def scoped(model, id): 
    return model.query.filter_by(id=id, workspace_id=g.ws).first_or_404()

def apply_task(t, data):
    if "title" in data: t.title = text(data, "title")
    if "description" in data: t.description = str(data["description"])[:5000]
    for key, allowed in (("status", STATUSES), ("priority", PRIORITIES)):
        if key in data:
            if data[key] not in allowed: abort(400, f"Unknown {key}.")
            setattr(t, key, data[key])
    if "due" in data:
        try: t.due = date.fromisoformat(data["due"]) if data["due"] else None
        except (ValueError, TypeError): abort(400, "Use a YYYY-MM-DD date.")
    if "assignee_id" in data:
        uid = data["assignee_id"]
        if uid is not None and uid != t.assignee_id:
            m = Membership.query.filter_by(user_id=uid, workspace_id=g.ws).first()
            if not m or (m.role != "Admin" and uid not in member_ids(ProjectMember, project_id=t.project_id)):
                abort(400, "Add that person to the project first.")
        t.assignee_id = uid

def create_app(config=None):
    app = Flask(__name__)
    app.config.update(SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL"), SECRET_KEY=os.getenv("SECRET_KEY"),
        SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=os.getenv("SESSION_COOKIE_SECURE", "true") == "true",
        APP_ENV=os.getenv("APP_ENV", "production"), FRONTEND_ORIGIN=os.getenv("FRONTEND_ORIGIN", "http://localhost:5173"),
        SMTP_HOST=os.getenv("SMTP_HOST"), SMTP_PORT=int(os.getenv("SMTP_PORT", "587")), SMTP_USER=os.getenv("SMTP_USER"),
        SMTP_PASSWORD=os.getenv("SMTP_PASSWORD"), MAIL_FROM=os.getenv("MAIL_FROM", "noreply@example.test"))
    app.config.update(config or {})
    if not app.config["SECRET_KEY"] or not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("Set SECRET_KEY and DATABASE_URL (see .env.example).")
    db.init_app(app); Migrate(app, db)

    @app.before_request
    def csrf():  # cross-site pages can't set this header without a CORS grant
        if request.method not in ("GET", "HEAD", "OPTIONS") and request.headers.get("X-Orbit") != "1":
            abort(403, "Missing request header.")

    @app.before_request
    def limit_auth():
        if request.method == "POST" and request.path in ("/api/v1/login", "/api/v1/register",
                "/api/v1/password/forgot", "/api/v1/password/reset", "/api/v1/invites/accept"):
            throttle("ip", request.remote_addr, 30)

    @app.errorhandler(HTTPException)
    def err(e): return jsonify(error=e.description), e.code

    @app.get("/api/v1/health")
    def health(): return {"ok": True}

    @app.post("/api/v1/register")
    def register():
        d = body(); email = text(d, "email", 254).lower()
        if User.query.filter_by(email=email).first(): abort(409, "That email is already registered.")
        u = User(name=text(d, "name", 120), email=email, password=password(d))
        w = Workspace(name=text(d, "workspace", 120)); db.session.add_all([u, w]); db.session.flush()
        db.session.add(Membership(user_id=u.id, workspace_id=w.id, role="Admin")); db.session.commit()
        sign_in(u)
        return {"ok": True}, 201

    @app.post("/api/v1/login")
    def login():
        d = body(); email = str(d.get("email", "")).strip().lower()
        throttle("login", f"{email}|{request.remote_addr}", 8)
        u = User.query.filter_by(email=email).first()
        try:
            if not u: abort(401, "Wrong email or password.")
            ph.verify(u.password, str(d.get("password", "")))
        except VerifyMismatchError: abort(401, "Wrong email or password.")
        sign_in(u)
        return {"ok": True}

    @app.post("/api/v1/logout")
    def logout(): session.clear(); return {"ok": True}

    @app.get("/api/v1/bootstrap")
    @auth()
    def bootstrap():
        rows = db.session.query(Membership, User).join(User, User.id == Membership.user_id).filter(Membership.workspace_id == g.ws)
        return dict(me=dict(id=g.m.user_id, role=g.m.role), workspace=db.session.get(Workspace, g.ws).name,
            members=[dict(id=u.id, name=u.name, email=u.email, role=m.role) for m, u in rows],
            projects=[dict(id=p.id, name=p.name, user_ids=member_ids(ProjectMember, project_id=p.id)) for p in visible_projects().order_by(Project.id)],
            teams=[dict(id=x.id, name=x.name, user_ids=member_ids(TeamMember, team_id=x.id)) for x in Team.query.filter_by(workspace_id=g.ws).order_by(Team.id)],
            tasks=[task_json(t) for t in Task.query.filter(Task.project_id.in_([p.id for p in visible_projects()])).order_by(Task.id)])

    @app.post("/api/v1/invites")
    @auth("Admin")
    def invite():
        d = body(); email = text(d, "email", 254).lower()
        if d.get("role") not in ROLES: abort(400, "Unknown role.")
        if User.query.filter_by(email=email).first(): abort(409, "That email is already registered.")
        link = issue("invite", email, 72, workspace_id=g.ws, role=d["role"])
        send(email, "Your Orbit invitation", link)
        return {"link": link}, 201

    @app.post("/api/v1/invites/accept")
    def accept():
        d = body(); name, hashed = text(d, "name", 120), password(d)
        t = redeem("invite", d.get("token"))
        if User.query.filter_by(email=t.email).first(): abort(409, "That email is already registered.")
        u = User(name=name, email=t.email, password=hashed); db.session.add(u); db.session.flush()
        db.session.add(Membership(user_id=u.id, workspace_id=t.workspace_id, role=t.role)); db.session.commit()
        sign_in(u)
        return {"ok": True}, 201

    @app.post("/api/v1/password/forgot")
    def forgot():
        email = text(body(), "email", 254).lower()
        if allowed("forgot", email, 3) and User.query.filter_by(email=email).first(): send(email, "Reset your Orbit password", issue("reset", email, 1))
        return {"ok": True}  # same answer whether or not the account exists

    @app.post("/api/v1/password/reset")
    def reset():
        d = body(); hashed = password(d); t = redeem("reset", d.get("token"))
        u = User.query.filter_by(email=t.email).first_or_404()
        u.password = hashed; u.session_version += 1; db.session.commit(); session.clear()
        return {"ok": True}

    @app.post("/api/v1/projects")
    @auth("Admin", "Manager")
    def add_project():
        p = Project(workspace_id=g.ws, name=text(body(), "name", 160)); db.session.add(p); db.session.flush()
        db.session.add(ProjectMember(project_id=p.id, user_id=g.m.user_id)); record(p.id, f"created project {p.name}"); db.session.commit()
        return {"id": p.id}, 201

    @app.post("/api/v1/tasks")
    @auth("Admin", "Manager")
    def add_task():
        d = body(); p = project_or_404(d.get("project_id"))
        t = Task(workspace_id=g.ws, project_id=p.id, title=text(d, "title")); apply_task(t, d)
        db.session.add(t); record(p.id, f"created “{t.title}”", t.assignee_id); db.session.commit()
        return task_json(t), 201

    @app.patch("/api/v1/tasks/<int:id>")
    @auth()
    def edit_task(id):
        t, d = task_or_404(id), body()
        if g.m.role == "Member" and (t.assignee_id != g.m.user_id or set(d) - {"status", "description"}):
            abort(403, "Members can update status and description of their own tasks.")
        before = (t.assignee_id, t.status)
        apply_task(t, d)
        if t.assignee_id != before[0]: record(t.project_id, f"changed who is assigned to “{t.title}”", t.assignee_id, before[0])
        elif t.status != before[1]: record(t.project_id, f"moved “{t.title}” to {t.status}", t.assignee_id)
        else: record(t.project_id, f"updated “{t.title}”", t.assignee_id)
        db.session.commit()
        return task_json(t)

    @app.delete("/api/v1/tasks/<int:id>")
    @auth("Admin", "Manager")
    def delete_task(id):
        t = task_or_404(id); Comment.query.filter_by(task_id=t.id).delete(); record(t.project_id, f"deleted “{t.title}”", t.assignee_id); db.session.delete(t); db.session.commit()
        return {"ok": True}

    @app.post("/api/v1/tasks/<int:id>/claim")
    @auth()
    def claim(id):
        task_or_404(id)
        n = Task.query.filter_by(id=id, workspace_id=g.ws, assignee_id=None).update({"assignee_id": g.m.user_id})
        if not n: abort(409, "Someone already claimed this task.")
        t = db.session.get(Task, id); record(t.project_id, f"claimed “{t.title}”"); db.session.commit()
        return {"ok": True}

    @app.route("/api/v1/tasks/<int:id>/comments", methods=["GET", "POST"])
    @auth()
    def comments(id):
        t = task_or_404(id)
        if request.method == "POST":
            db.session.add(Comment(task_id=id, user_id=g.m.user_id, text=text(body(), "text", 2000)))
            earlier = [c.user_id for c in Comment.query.filter_by(task_id=id)]
            record(t.project_id, f"commented on “{t.title}”", t.assignee_id, *earlier); db.session.commit()
        return jsonify([dict(id=c.id, user_id=c.user_id, text=c.text) for c in Comment.query.filter_by(task_id=id).order_by(Comment.id)])

    @app.put("/api/v1/projects/<int:id>/members")
    @auth("Admin", "Manager")
    def project_members(id):
        project_or_404(id); ids = set_members(ProjectMember, "project_id", id)
        record(id, "changed the project's members")
        admins = {m.user_id for m in Membership.query.filter_by(workspace_id=g.ws, role="Admin")}
        for t in Task.query.filter_by(project_id=id):  # removed people lose their assignments
            if t.assignee_id not in ids | admins: t.assignee_id = None
        db.session.commit()
        return {"ok": True}

    @app.get("/api/v1/feed")
    @auth()
    def feed():
        ids = [p.id for p in visible_projects()]
        acts = Activity.query.filter(Activity.project_id.in_(ids)).order_by(Activity.id.desc()).limit(50)
        notes = Notification.query.filter(Notification.user_id == g.m.user_id, Notification.project_id.in_(ids))
        return dict(activity=[dict(id=a.id, text=a.text, at=a.at.isoformat() + "Z") for a in acts],
            unread=notes.filter_by(read=False).count(),
            notifications=[dict(id=n.id, text=n.text, read=n.read) for n in notes.order_by(Notification.id.desc()).limit(50)])

    @app.post("/api/v1/notifications/read")
    @auth()
    def mark_read():
        Notification.query.filter_by(user_id=g.m.user_id, workspace_id=g.ws).update({"read": True}); db.session.commit()
        return {"ok": True}

    @app.post("/api/v1/teams")
    @auth("Admin", "Manager")
    def add_team():
        x = Team(workspace_id=g.ws, name=text(body(), "name", 120)); db.session.add(x); db.session.commit()
        return {"id": x.id}, 201

    @app.put("/api/v1/teams/<int:id>/members")
    @auth("Admin", "Manager")
    def team_members(id):
        scoped(Team, id); set_members(TeamMember, "team_id", id); db.session.commit()
        return {"ok": True}

    return app
