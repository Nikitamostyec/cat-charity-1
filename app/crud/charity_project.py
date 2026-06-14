from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.charity_project import CharityProject


async def get_project_by_id(session: AsyncSession, project_id: int):
    result = await session.execute(
        select(CharityProject).where(CharityProject.id == project_id)
    )
    return result.scalars().first()


async def get_project_by_name(session: AsyncSession,
                              name: str,
                              exclude_id: int = None):
    query = select(CharityProject).where(CharityProject.name == name)
    if exclude_id:
        query = query.where(CharityProject.id != exclude_id)
    result = await session.execute(query)
    return result.scalars().first()


async def get_open_projects(session: AsyncSession):
    result = await session.execute(
        select(CharityProject)
        .where(CharityProject.fully_invested == False) # noqa
        .order_by(CharityProject.create_date)
    )
    return list(result.scalars().all())


async def create_project(session: AsyncSession, project_data: dict):
    project = CharityProject(**project_data)
    session.add(project)
    await session.flush()
    return project


async def update_project(session: AsyncSession, project: CharityProject,
                         update_data: dict):
    for field, value in update_data.items():
        setattr(project, field, value)
    return project


async def delete_project(session: AsyncSession, project: CharityProject):
    await session.delete(project)
