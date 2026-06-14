from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class CRUDBase:
    def __init__(self, model):
        self.model = model

    async def get_by_id(self, session: AsyncSession, obj_id: int):
        result = await session.execute(
            select(self.model).where(self.model.id == obj_id)
        )
        return result.scalars().first()

    async def get_all(self, session: AsyncSession):
        """Получить все записи"""
        result = await session.execute(select(self.model))
        return list(result.scalars().all())

    async def get_uninvested(self, session: AsyncSession):
        """Получить все не закрытые записи"""
        result = await session.execute(
            select(self.model)
            .where(self.model.fully_invested == False) # noqa
            .order_by(self.model.create_date)
        )
        return list(result.scalars().all())

    async def create(self, session: AsyncSession, obj_data: dict):
        obj = self.model(**obj_data)
        session.add(obj)
        await session.flush()
        return obj

    async def update(self, session: AsyncSession, obj, update_data: dict):
        for field, value in update_data.items():
            setattr(obj, field, value)
        return obj

    async def delete(self, session: AsyncSession, obj):
        await session.delete(obj)
        return obj