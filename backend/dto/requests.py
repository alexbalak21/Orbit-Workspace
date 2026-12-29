"""Validated input. Controllers build these; services never read raw JSON."""
from dataclasses import dataclass
from datetime import date
from errors import AppError

ROLES = ("Admin", "Manager", "Member")
STATUSES = ("To Do", "In Progress", "On Hold", "Completed")
PRIORITIES = ("Low", "Medium", "High", "Urgent")

def text(data, key, limit=200):
    v = data.get(key)
    if not isinstance(v, str) or not v.strip() or len(v.strip()) > limit: raise AppError(f"Enter a valid {key}.")
    return v.strip()

def email(data): return text(data, "email", 254).lower()

def password(data):
    v = data.get("password")
    if not isinstance(v, str) or not 10 <= len(v) <= 200: raise AppError("Password needs 10 to 200 characters.")
    return v

def role(data):
    if data.get("role") not in ROLES: raise AppError("Unknown role.")
    return data["role"]

def user_ids(data):
    ids = data.get("user_ids")
    if not isinstance(ids, list) or not all(type(i) is int for i in ids): raise AppError("Send user_ids as a list.")
    return set(ids)

@dataclass
class RegisterRequest:
    name: str; email: str; password: str; workspace: str
    @classmethod
    def parse(cls, d): return cls(text(d, "name", 120), email(d), password(d), text(d, "workspace", 120))

@dataclass
class TaskChanges:
    values: dict  # only the fields the client sent
    fields: set

    @classmethod
    def parse(cls, d):
        v = {}
        if "title" in d: v["title"] = text(d, "title")
        if "description" in d: v["description"] = str(d["description"])[:5000]
        for key, allowed in (("status", STATUSES), ("priority", PRIORITIES)):
            if key in d:
                if d[key] not in allowed: raise AppError(f"Unknown {key}.")
                v[key] = d[key]
        if "due" in d:
            try: v["due"] = date.fromisoformat(d["due"]) if d["due"] else None
            except (ValueError, TypeError): raise AppError("Use a YYYY-MM-DD date.")
        if "assignee_id" in d: v["assignee_id"] = d["assignee_id"]
        return cls(v, set(d))
