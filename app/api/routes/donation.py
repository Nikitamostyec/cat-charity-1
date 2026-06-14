from datetime import datetime

from fastapi import APIRouter

from app.api.deps import SessionDep
from app.crud.donation import donation_crud
from app.crud.charity_project import charity_project_crud
from app.schemas.donation import (DonationCreate,
                                  DonationCreateResponse, DonationDB)
from app.services.investment import invest_funds

router = APIRouter(prefix="/donation", tags=["Пожертвования"])


@router.post("/", response_model=DonationCreateResponse)
async def create_donation(donation_in: DonationCreate, session: SessionDep):
    donation = await donation_crud.create(
        session,
        {**donation_in.model_dump(), "create_date": datetime.now()}
    )

    open_projects = await charity_project_crud.get_uninvested(session)
    uninvested_donations = await donation_crud.get_uninvested(session)

    # Инвестируем
    updated_projects, updated_donations = invest_funds(open_projects,
                                                       uninvested_donations)

    # Сохраняем изменения
    for project in updated_projects:
        session.add(project)
    for don in updated_donations:
        session.add(don)

    await session.commit()
    await session.refresh(donation)
    return donation


@router.get("/", response_model=list[DonationDB])
async def get_all_donations(session: SessionDep):
    return await donation_crud.get_all(session)