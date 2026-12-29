from extensions import db
def pk(): return db.Column(db.Integer, primary_key=True)
def fk(table, **kw): return db.Column(db.ForeignKey(table), index=True, **{"nullable": False, **kw})
