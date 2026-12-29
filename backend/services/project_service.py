from errors import AppError
from extensions import db
from repositories import memberships, project_members, projects, tasks, team_members, teams
from .feed_service import FeedService

class ProjectService:
    def __init__(self, feed=None): self.feed = feed or FeedService()

    def create(self, member, name):
        p = projects.add(workspace_id=member.workspace_id, name=name)
        project_members.add(project_id=p.id, user_id=member.user_id)
        self.feed.record(member, p.id, f"created project {p.name}")
        db.session.commit()
        return p

    def create_team(self, member, name):
        team = teams.add(workspace_id=member.workspace_id, name=name); db.session.commit()
        return team

    def _replace(self, repo, member, ids, **by):
        workspace = {m.user_id for m in memberships.all(workspace_id=member.workspace_id)}
        if ids - workspace: raise AppError("Someone on that list isn't in this workspace.")
        repo.delete(**by)
        for uid in ids: repo.add(user_id=uid, **by)

    def set_team_members(self, member, team_id, ids):
        teams.require(id=team_id, workspace_id=member.workspace_id)
        self._replace(team_members, member, ids, team_id=team_id)
        db.session.commit()

    def set_project_members(self, member, project_id, ids):
        projects.require_visible(member, project_id)
        self._replace(project_members, member, ids, project_id=project_id)
        self.feed.record(member, project_id, "changed the project's members")
        admins = {m.user_id for m in memberships.all(workspace_id=member.workspace_id, role="Admin")}
        for t in tasks.all(project_id=project_id):
            if t.assignee_id not in ids | admins: t.assignee_id = None
        db.session.commit()

    def member_ids(self, repo, **by): return sorted(r.user_id for r in repo.all(**by))
