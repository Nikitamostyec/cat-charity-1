from app.crud.base import CRUDBase

from app.models.charity_project import CharityProject

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class CRUDCharityProject(CRUDBase):
    def __init__(self):
        super().__init__(CharityProject)

    async def get_by_name(self, session: AsyncSession,
                          name: str,
                          exclude_id: int = None):
        query = select(self.model).where(self.model.name == name)
        if exclude_id:
            query = query.where(self.model.id != exclude_id)
        result = await session.execute(query)
        return result.scalars().first()


charity_project_crud = CRUDCharityProject()
