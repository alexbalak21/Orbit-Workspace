from flask import Blueprint
from dto import responses
from security import current_member, login_required
from services.feed_service import FeedService
from services.workspace_service import WorkspaceService

bp, service, feeds = Blueprint("workspace", __name__), WorkspaceService(), FeedService()

@bp.get("/health")
def health(): return {"ok": True}

@bp.get("/bootstrap")
@login_required()
def bootstrap(): return service.bootstrap(current_member())

@bp.get("/feed")
@login_required()
def feed():
    acts, notes, unread = feeds.feed(current_member())
    return dict(activity=[responses.activity(a) for a in acts], unread=unread,
                notifications=[responses.notification(n) for n in notes])

@bp.post("/notifications/read")
@login_required()
def mark_read():
    feeds.mark_read(current_member())
    return {"ok": True}
