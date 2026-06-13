from sqlalchemy import Column, String, Text, Integer # noqa

from app.models.base import BaseModel
from app.constants import MAX_LENGTH


class CharityProject(BaseModel):
    __tablename__ = "charityproject"

    name = Column(String(MAX_LENGTH), unique=True, nullable=False)
    description = Column(Text, nullable=False)
