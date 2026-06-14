from datetime import datetime

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import SessionDep
from app.crud.charity_project import (
    get_project_by_id,
    create_project as crud_create_project,
    update_project as crud_update_project,
    delete_project as crud_delete_project,
    get_open_projects,
)
from app.crud.donation import get_uninvested_donations
from app.models.charity_project import CharityProject
from app.schemas.charity_project import (CharityProjectCreate,
                                         CharityProjectUpdate,
                                         CharityProjectDB)
from app.services.investment import invest_funds
from app.validators.charity_project import (
    validate_project_name_unique,
    validate_project_not_closed,
    validate_full_amount_not_less_than_invested,
    validate_project_can_be_deleted,
)

router = APIRouter(prefix="/charity_project", tags=["Проекты"])


@router.post("/", response_model=CharityProjectDB)
async def create_project(project_in: CharityProjectCreate,
                         session: SessionDep):
    await validate_project_name_unique(session, project_in.name)

    project = await crud_create_project(
        session,
        {
            **project_in.model_dump(),
            "create_date": datetime.now()
        }
    )
    open_projects = await get_open_projects(session)
    uninvested_donations = await get_uninvested_donations(session)

    updated_projects, updated_donations = invest_funds(open_projects,
                                                       uninvested_donations)

    for p in updated_projects: # noqa
        await crud_update_project(session, p, {})
    for d in updated_donations: # noqa
        session.add(d)

    await session.commit()
    await session.refresh(project)
    return project


@router.get("/", response_model=list[CharityProjectDB])
async def get_all_projects(session: SessionDep):
    result = await session.execute(select(CharityProject))
    return result.scalars().all()


@router.patch("/{project_id}", response_model=CharityProjectDB)
async def update_project(project_id: int, update_data: CharityProjectUpdate,
                         session: SessionDep):
    project = await get_project_by_id(session, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Проект не найден")

    validate_project_not_closed(project)

    update_dict = update_data.model_dump(exclude_unset=True)

    if "name" in update_dict:
        await validate_project_name_unique(session,
                                           update_dict["name"], project_id)

    if "full_amount" in update_dict:
        validate_full_amount_not_less_than_invested(update_dict["full_amount"],
                                                    project.invested_amount)

        if update_dict["full_amount"] == project.invested_amount:
            project.fully_invested = True
            project.close_date = datetime.now()

    await crud_update_project(session, project, update_dict)
    await session.commit()
    await session.refresh(project)
    return project


@router.delete("/{project_id}", response_model=CharityProjectDB)
async def delete_project(project_id: int, session: SessionDep):
    project = await get_project_by_id(session, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Проект не найден")

    validate_project_can_be_deleted(project)

    await crud_delete_project(session, project)
    await session.commit()
    return project
