from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

from fastapi_app.core.config import settings
from fastapi_app.utils.naming import make_tablename


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=settings.db.naming_convention)

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if not getattr(cls, "__abstract__", False) and "__tablename__" not in cls.__dict__:
            cls.__tablename__ = make_tablename(cls)
