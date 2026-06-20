from typing import Any, Generic, TypeVar
from sqlalchemy.orm import Session

ModelType = TypeVar("ModelType")

class BaseRepository(Generic[ModelType]):
    def __init__(self, db: Session, model: type[ModelType]):
        self.db = db
        self.model = model

    def get(self, item_id: int):
        return self.db.query(self.model).filter(self.model.id == item_id, self.model.is_deleted == False).first()

    def list(self, skip: int = 0, limit: int = 100):
        return self.db.query(self.model).filter(self.model.is_deleted == False).offset(skip).limit(limit).all()

    def create(self, data: dict[str, Any]):
        obj = self.model(**data)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj, data: dict[str, Any]):
        for key, value in data.items():
            if value is not None and hasattr(obj, key):
                setattr(obj, key, value)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def soft_delete(self, obj, actor: str = "system"):
        obj.is_deleted = True
        obj.updated_by = actor
        self.db.commit()
        return obj
