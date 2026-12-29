from datetime import datetime, timezone
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
db, migrate = SQLAlchemy(), Migrate()
def now(): return datetime.now(timezone.utc).replace(tzinfo=None)
