from datetime import datetime

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import SessionDep
from app.models.donation import Donation
from app.schemas.donation import (DonationCreate,
                                  DonationCreateResponse,
                                  DonationDB)
from app.services.investment import invest_funds


router = APIRouter(prefix="/donation", tags=["Пожертвования"])


@router.post("/", response_model=DonationCreateResponse)
async def create_donation(donation_in: DonationCreate, session: SessionDep):
    donation = Donation(
        **donation_in.model_dump(),
        create_date=datetime.now()
    )
    session.add(donation)
    await session.flush()

    await invest_funds(session)
    await session.commit()
    await session.refresh(donation)
    return donation


@router.get("/", response_model=list[DonationDB])
async def get_all_donations(session: SessionDep):
    result = await session.execute(select(Donation))
    return result.scalars().all()
