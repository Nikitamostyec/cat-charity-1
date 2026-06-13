from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.charity_project import CharityProject
from app.models.donation import Donation


async def invest_funds(session: AsyncSession) -> None:
    projects_result = await session.execute(
        select(CharityProject)
        .where(CharityProject.fully_invested == False)  # noqa
        .order_by(CharityProject.create_date)
    )
    open_projects = list(projects_result.scalars().all())

    donations_result = await session.execute(
        select(Donation)
        .where(Donation.fully_invested == False) # noqa
        .order_by(Donation.create_date)
    )
    open_donations = list(donations_result.scalars().all())

    i = j = 0 # noqa
    while i < len(open_projects) and j < len(open_donations):
        project = open_projects[i]
        donation = open_donations[j]

        need = project.full_amount - project.invested_amount
        available = donation.full_amount - donation.invested_amount
        transfer = min(need, available)

        project.invested_amount += transfer
        donation.invested_amount += transfer

        if project.invested_amount >= project.full_amount:
            project.fully_invested = True
            project.close_date = donation.create_date

        if donation.invested_amount >= donation.full_amount:
            donation.fully_invested = True
            donation.close_date = donation.create_date

        if project.fully_invested:
            i += 1
        if donation.fully_invested:
            j += 1