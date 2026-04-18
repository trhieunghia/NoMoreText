from typing import Any, Generic, TypeVar

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    def __init__(self, db: Session, model: type[ModelT]) -> None:
        self.db = db
        self.model = model

    def create(self, **data: Any) -> ModelT:
        obj = self.model(**data)  # type: ignore[misc]
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def get(self, obj_id: str) -> ModelT | None:
        return self.db.get(self.model, obj_id)

    def list(self, limit: int = 100, offset: int = 0) -> list[ModelT]:
        stmt: Select[Any] = select(self.model).limit(limit).offset(offset)
        return list(self.db.scalars(stmt).all())

    def delete(self, obj_id: str) -> bool:
        obj = self.get(obj_id)
        if obj is None:
            return False
        self.db.delete(obj)
        self.db.commit()
        return True

    def update(self, obj_id: str, **data: Any) -> ModelT | None:
        obj = self.get(obj_id)
        if obj is None:
            return None
        for key, value in data.items():
            setattr(obj, key, value)
        self.db.commit()
        self.db.refresh(obj)
        return obj
