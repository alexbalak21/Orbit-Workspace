from errors import AppError, Conflict, Forbidden
from extensions import db
from repositories import comments, memberships, project_members, projects, tasks
from .feed_service import FeedService

class TaskService:
    def __init__(self, feed=None): self.feed = feed or FeedService()

    def require(self, member, id):
        task = tasks.require(id=id, workspace_id=member.workspace_id)
        projects.require_visible(member, task.project_id)
        return task

    def _apply(self, member, task, values):
        uid = values.get("assignee_id")
        if uid is not None and uid != task.assignee_id:
            m = memberships.first(user_id=uid, workspace_id=member.workspace_id)
            if not m or (m.role != "Admin" and not project_members.first(project_id=task.project_id, user_id=uid)):
                raise AppError("Add that person to the project first.")
        for key, value in values.items(): setattr(task, key, value)

    def create(self, member, project_id, changes):
        project = projects.require_visible(member, project_id)
        if "title" not in changes.values: raise AppError("Enter a valid title.")
        task = tasks.model(workspace_id=member.workspace_id, project_id=project.id)
        self._apply(member, task, changes.values)
        db.session.add(task)
        self.feed.record(member, project.id, f"created “{task.title}”", task.assignee_id)
        db.session.commit()
        return task

    def update(self, member, id, changes):
        task = self.require(member, id)
        if member.role == "Member" and (task.assignee_id != member.user_id or changes.fields - {"status", "description"}):
            raise Forbidden("Members can update status and description of their own tasks.")
        assignee, status = task.assignee_id, task.status
        self._apply(member, task, changes.values)
        if task.assignee_id != assignee: what, who = f"changed who is assigned to “{task.title}”", (task.assignee_id, assignee)
        elif task.status != status: what, who = f"moved “{task.title}” to {task.status}", (task.assignee_id,)
        else: what, who = f"updated “{task.title}”", (task.assignee_id,)
        self.feed.record(member, task.project_id, what, *who)
        db.session.commit()
        return task

    def delete(self, member, id):
        task = self.require(member, id)
        comments.delete(task_id=task.id)
        self.feed.record(member, task.project_id, f"deleted “{task.title}”", task.assignee_id)
        db.session.delete(task); db.session.commit()

    def claim(self, member, id):
        task = self.require(member, id)
        if not tasks.query(id=id, assignee_id=None).update({"assignee_id": member.user_id}):
            raise Conflict("Someone already claimed this task.")
        self.feed.record(member, task.project_id, f"claimed “{task.title}”")
        db.session.commit()

    def comments(self, member, id):
        self.require(member, id)
        return comments.all(task_id=id)

    def comment(self, member, id, message):
        task = self.require(member, id)
        comments.add(task_id=id, user_id=member.user_id, text=message)
        self.feed.record(member, task.project_id, f"commented on “{task.title}”", task.assignee_id,
                         *[c.user_id for c in comments.all(task_id=id)])
        db.session.commit()
