from errors import NotFound
from extensions import db

class Repository:
    def __init__(self, model): self.model = model
    def query(self, **by): return self.model.query.filter_by(**by)
    def get(self, id): return db.session.get(self.model, id)
    def first(self, **by): return self.query(**by).first()
    def all(self, **by): return self.query(**by).order_by(self.model.id).all()
    def require(self, **by):
        row = self.first(**by)
        if not row: raise NotFound("Not found.")
        return row
    def add(self, **values):
        row = self.model(**values); db.session.add(row); db.session.flush()
        return row
    def delete(self, **by): return self.query(**by).delete()
