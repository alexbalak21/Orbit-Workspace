import hashlib
from datetime import timedelta
from errors import TooMany
from extensions import db, now
from repositories import hits

class RateLimitService:
    @staticmethod
    def allowed(name, value, limit, minutes=15):
        key = hashlib.sha256(f"{name}:{value}".encode()).hexdigest()
        hits.query().filter(hits.model.at < now() - timedelta(minutes=minutes)).delete()
        ok = hits.query(key=key).count() < limit
        if ok: hits.add(key=key, at=now())
        db.session.commit()
        return ok

    @classmethod
    def throttle(cls, name, value, limit):
        if not cls.allowed(name, value, limit): raise TooMany("Too many attempts. Wait 15 minutes and try again.")
