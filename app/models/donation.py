from sqlalchemy import Column, String, Integer # noqa

from app.models.base import BaseModel


class Donation(BaseModel):
    __tablename__ = "donation"

    comment = Column(String, nullable=True)
