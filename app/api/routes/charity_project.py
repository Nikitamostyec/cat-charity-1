from datetime import datetime

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.api.deps import SessionDep
from app.models.charity_project import CharityProject
from app.schemas.charity_project import (CharityProjectCreate,
                                         CharityProjectUpdate,
                                         CharityProjectDB)
from app.services.investment import invest_funds


router = APIRouter(prefix="/charity_project", tags=["Проекты"])


@router.post("/", response_model=CharityProjectDB)
async def create_project(project_in: CharityProjectCreate,
                         session: SessionDep):
    existing = await session.execute(
        select(CharityProject).where(CharityProject.name == project_in.name)
    )
    if existing.scalars().first():
        raise HTTPException(400, "Проект с таким именем уже существует")

    project = CharityProject(
        **project_in.model_dump(),
        create_date=datetime.now()
    )
    session.add(project)
    await session.flush()

    await invest_funds(session)
    await session.commit()
    await session.refresh(project)
    return project


@router.get("/", response_model=list[CharityProjectDB])
async def get_all_projects(session: SessionDep):
    result = await session.execute(select(CharityProject))
    return result.scalars().all()


@router.patch("/{project_id}", response_model=CharityProjectDB)
async def update_project(
    project_id: int,
    update_data: CharityProjectUpdate,
    session: SessionDep
):
    result = await session.execute(
        select(CharityProject).where(CharityProject.id == project_id)
    )
    project = result.scalars().first()

    if not project:
        raise HTTPException(404, "Проект не найден")

    if project.fully_invested:
        raise HTTPException(400, "Нельзя редактировать закрытый проект")

    update_dict = update_data.model_dump(exclude_unset=True)

    if "name" in update_dict:
        existing = await session.execute(
            select(CharityProject).where(
                CharityProject.name == update_dict["name"],
                CharityProject.id != project_id
            )
        )
        if existing.scalars().first():
            raise HTTPException(400, "Проект с таким именем уже существует")

    if "full_amount" in update_dict:
        if update_dict["full_amount"] < project.invested_amount:
            raise HTTPException(
                400,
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
    result = await session.execute(
        select(CharityProject).where(CharityProject.id == project_id)
    )
    project = result.scalars().first()

    if not project:
        raise HTTPException(404, "Проект не найден")

    if project.invested_amount > 0:
        raise HTTPException(400,
                            "Нельзя удалить проект, в которыйвнесены средства")

    if project.fully_invested:
        raise HTTPException(400, "Нельзя удалить закрытый проект")

    await session.delete(project)
    await session.commit()

    return project
