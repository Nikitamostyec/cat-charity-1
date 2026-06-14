from datetime import datetime

from fastapi import APIRouter, HTTPException, status

from app.api.deps import SessionDep
from app.crud.charity_project import charity_project_crud
from app.crud.donation import donation_crud
from app.schemas.charity_project import (CharityProjectCreate,
                                         CharityProjectUpdate,
                                         CharityProjectDB)
from app.services.investment import invest_funds

router = APIRouter(prefix="/charity_project", tags=["Проекты"])


@router.post("/", response_model=CharityProjectDB)
async def create_project(project_in: CharityProjectCreate,
                         session: SessionDep):
    existing = await charity_project_crud.get_by_name(session, project_in.name)
    if existing:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "Проект с таким именем уже существует")

    project = await charity_project_crud.create(
        session,
        {**project_in.model_dump(), "create_date": datetime.now()}
    )

    open_projects = await charity_project_crud.get_uninvested(session)
    uninvested_donations = await donation_crud.get_uninvested(session)

    updated_projects, updated_donations = invest_funds(open_projects,
                                                       uninvested_donations)

    for p in updated_projects: # noqa
        session.add(p)
    for d in updated_donations: # noqa
        session.add(d)

    await session.commit()
    await session.refresh(project)
    return project


@router.get("/", response_model=list[CharityProjectDB])
async def get_all_projects(session: SessionDep):
    return await charity_project_crud.get_all(session)


@router.patch("/{project_id}", response_model=CharityProjectDB)
async def update_project(project_id: int,
                         update_data: CharityProjectUpdate,
                         session: SessionDep):
    project = await charity_project_crud.get_by_id(session, project_id)
    if not project:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Проект не найден")

    if project.fully_invested:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "Нельзя редактировать закрытый проект")

    update_dict = update_data.model_dump(exclude_unset=True)

    if "name" in update_dict:
        existing = await charity_project_crud.get_by_name(session,
                                                          update_dict["name"],
                                                          project_id)
        if existing:
            raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                "Проект с таким именем уже существует")

    if "full_amount" in update_dict:
        if update_dict["full_amount"] < project.invested_amount:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "Новая требуемая сумма не может быть меньше уже собранной"
            )
        if update_dict["full_amount"] == project.invested_amount:
            project.fully_invested = True
            project.close_date = datetime.now()

    for field, value in update_dict.items():
        setattr(project, field, value)

    await session.commit()
    await session.refresh(project)
    return project


@router.delete("/{project_id}", response_model=CharityProjectDB)
async def delete_project(project_id: int, session: SessionDep):

    project = await charity_project_crud.get_by_id(session, project_id)
    if not project:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            "Проект не найден")

    if project.invested_amount > 0:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "Нельзя удалить проект, в которыйнесены средства")
    if project.fully_invested:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "Нельзя удалить закрытый проект")

    await charity_project_crud.delete(session, project)
    await session.commit()
    return project
