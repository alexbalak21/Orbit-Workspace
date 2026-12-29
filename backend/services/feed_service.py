from extensions import db, now
from repositories import activities, notifications, projects, users

class FeedService:
    def record(self, member, project_id, what, *notify):  # the caller commits
        line = f"{users.get(member.user_id).name} {what}"[:300]
        common = dict(workspace_id=member.workspace_id, project_id=project_id, text=line)
        activities.add(actor_id=member.user_id, at=now(), **common)
        for uid in set(notify) - {None, member.user_id}: notifications.add(user_id=uid, **common)

    def feed(self, member):
        ids = [p.id for p in projects.visible(member)]
        def latest(repo, **by):
            return repo.query(**by).filter(repo.model.project_id.in_(ids)).order_by(repo.model.id.desc())
        notes = latest(notifications, user_id=member.user_id)
        return latest(activities).limit(50).all(), notes.limit(50).all(), notes.filter(notifications.model.read.is_(False)).count()

    def mark_read(self, member):
        notifications.query(user_id=member.user_id, workspace_id=member.workspace_id).update({"read": True})
        db.session.commit()
