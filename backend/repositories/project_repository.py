from extensions import db
from models import Project, ProjectMember
from .base import Repository

class ProjectRepository(Repository):
    def __init__(self): super().__init__(Project)

    def visible(self, member):
        q = self.query(workspace_id=member.workspace_id)
        if member.role != "Admin":
            q = q.filter(Project.id.in_(db.session.query(ProjectMember.project_id).filter_by(user_id=member.user_id)))
        return q.order_by(Project.id).all()

    def require_visible(self, member, id):
        for p in self.visible(member):
            if p.id == id: return p
        return self.require(id=None)
