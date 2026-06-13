from sqlalchemy import Column, String, Integer

from app.models.base import BaseModel


class Donation(BaseModel):
    __tablename__ = "donation"

    comment = Column(String, nullable=True)
    full_amount = Column(Integer, nullable=False)