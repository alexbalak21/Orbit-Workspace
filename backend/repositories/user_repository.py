from models import Membership, User
from .base import Repository

class UserRepository(Repository):
    def __init__(self): super().__init__(User)

    def in_workspace(self, workspace_id):
        return (Membership.query.join(User, User.id == Membership.user_id).add_entity(User)
                .filter(Membership.workspace_id == workspace_id).order_by(User.id).all())
