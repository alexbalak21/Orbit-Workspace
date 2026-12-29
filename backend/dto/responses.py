def task(t):
    return dict(id=t.id, project_id=t.project_id, title=t.title, description=t.description, status=t.status,
                priority=t.priority, due=t.due and t.due.isoformat(), assignee_id=t.assignee_id)
def member(m, u): return dict(id=u.id, name=u.name, email=u.email, role=m.role)
def group(g, ids): return dict(id=g.id, name=g.name, user_ids=ids)
def comment(c): return dict(id=c.id, user_id=c.user_id, text=c.text)
def activity(a): return dict(id=a.id, text=a.text, at=a.at.isoformat() + "Z")
def notification(n): return dict(id=n.id, text=n.text, read=n.read)
