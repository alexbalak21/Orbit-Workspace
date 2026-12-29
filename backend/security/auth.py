from functools import wraps
from flask import g, session
from errors import Forbidden, Unauthorized
from repositories import memberships, users

def sign_in(user):
    session.clear(); session["uid"], session["v"] = user.id, user.session_version

def sign_out(): session.clear()
def current_member(): return g.member

def login_required(*roles):
    def decorate(view):
        @wraps(view)
        def inner(*args, **kwargs):
            m = memberships.first(user_id=session.get("uid"))
            if not m or users.get(m.user_id).session_version != session.get("v"): raise Unauthorized("Sign in first.")
            if roles and m.role not in roles: raise Forbidden("Your role can't do that.")
            g.member = m
            return view(*args, **kwargs)
        return inner
    return decorate
