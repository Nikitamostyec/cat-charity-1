from pydantic import BaseModel, Field, ConfigDict # noqa

from pydantic.types import PositiveInt

from datetime import datetime
from typing import Optional


class DonationBase(BaseModel):
    comment: Optional[str] = None
    full_amount: PositiveInt


class DonationCreate(DonationBase):
    pass


class DonationCreateResponse(BaseModel):
    id: int
    full_amount: int
    comment: Optional[str] = None
    create_date: datetime

    model_config = ConfigDict(from_attributes=True)


class DonationDB(DonationBase):
    id: int
    invested_amount: int
    fully_invested: bool
    create_date: datetime
    close_date: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)