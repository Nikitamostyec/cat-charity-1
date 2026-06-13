# app/models/base.py
from sqlalchemy import Column, Integer, Boolean, DateTime
from sqlalchemy.sql import func

from app.core.db import Base


class BaseModel(Base):
    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)
    invested_amount = Column(Integer, default=0)
    fully_invested = Column(Boolean, default=False)
    create_date = Column(DateTime, server_default=func.now())
    close_date = Column(DateTime, nullable=True)
