from .base import Repository
from .project_repository import ProjectRepository
from .user_repository import UserRepository
import models as m

users = UserRepository()
projects = ProjectRepository()
workspaces, memberships, tokens = Repository(m.Workspace), Repository(m.Membership), Repository(m.Token)
teams, team_members, project_members = Repository(m.Team), Repository(m.TeamMember), Repository(m.ProjectMember)
tasks, comments = Repository(m.Task), Repository(m.Comment)
hits, activities, notifications = Repository(m.Hit), Repository(m.Activity), Repository(m.Notification)
