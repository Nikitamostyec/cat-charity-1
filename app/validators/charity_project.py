from fastapi import HTTPException, status

from app.crud.charity_project import get_project_by_name


async def validate_project_name_unique(session, name: str,
                                       exclude_id: int = None):
    existing = await get_project_by_name(session, name, exclude_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Проект с таким именем уже существует"
        )


def validate_project_not_closed(project):
    if project.fully_invested:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя редактировать закрытый проект"
        )


def validate_full_amount_not_less_than_invested(full_amount: int,
                                                invested_amount: int):
    if full_amount < invested_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Новая требуемая сумма не может быть меньше уже собранной"
        )


def validate_project_can_be_deleted(project):
    if project.invested_amount > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя удалить проект, в который уже внесены средства"
        )
    if project.fully_invested:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя удалить закрытый проект"
        )