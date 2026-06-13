from datetime import datetime

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import SessionDep
from app.crud.charity_project import get_open_projects
from app.crud.donation import get_uninvested_donations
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

    open_projects = await get_open_projects(session)
    uninvested_donations = await get_uninvested_donations(session)

    updated_projects, updated_donations = invest_funds(open_projects,
                                                       uninvested_donations)
    for project in updated_projects:
        session.add(project)
    for don in updated_donations:
        session.add(don)

    await session.commit()
    await session.refresh(donation)
    return donation


@router.get("/", response_model=list[DonationDB])
async def get_all_donations(session: SessionDep):
    result = await session.execute(select(Donation))
    return result.scalars().all()
