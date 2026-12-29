from dto import responses
from repositories import project_members, projects, tasks, team_members, teams, users, workspaces
from .project_service import ProjectService

class WorkspaceService:
    def __init__(self): self.groups = ProjectService()

    def bootstrap(self, member):
        visible, ids = projects.visible(member), self.groups.member_ids
        in_view = tasks.query().filter(tasks.model.project_id.in_([p.id for p in visible])).order_by(tasks.model.id)
        return dict(me=dict(id=member.user_id, role=member.role), workspace=workspaces.get(member.workspace_id).name,
            members=[responses.member(m, u) for m, u in users.in_workspace(member.workspace_id)],
            projects=[responses.group(p, ids(project_members, project_id=p.id)) for p in visible],
            teams=[responses.group(t, ids(team_members, team_id=t.id)) for t in teams.all(workspace_id=member.workspace_id)],
            tasks=[responses.task(t) for t in in_view])
