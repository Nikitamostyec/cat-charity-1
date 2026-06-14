from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.donation import Donation


class CRUDDonation(CRUDBase):
    def init(self):
        super().init(Donation)


donation_crud = CRUDDonation()


async def get_uninvested_donations(session: AsyncSession):
    result = await session.execute(
        select(Donation)
        .where(Donation.fully_invested.is_(False))
        .order_by(Donation.create_date)
    )
    return list(result.scalars().all())


async def create_donation(session: AsyncSession, donation_data: dict):
    donation = Donation(**donation_data)
    session.add(donation)
    await session.flush()
    return donation


async def update_donation(session: AsyncSession,
                          donation: Donation,
                          update_data: dict):
    for field, value in update_data.items():
        setattr(donation, field, value)
    return donation
