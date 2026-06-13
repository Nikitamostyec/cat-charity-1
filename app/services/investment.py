from datetime import datetime
from typing import List, Tuple

from app.models.charity_project import CharityProject
from app.models.donation import Donation


def invest_funds(
    projects: List[CharityProject],
    donations: List[Donation]
) -> Tuple[List[CharityProject], List[Donation]]:
    """Синхронная функция распределения инвестиций."""
    if not projects or not donations:
        return projects, donations

    i = j = 0 # noqa
    while i < len(projects) and j < len(donations):
        project = projects[i]
        donation = donations[j]

        need = project.full_amount - project.invested_amount
        available = donation.full_amount - donation.invested_amount
        transfer = min(need, available)

        project.invested_amount += transfer
        donation.invested_amount += transfer

        if project.invested_amount >= project.full_amount:
            project.fully_invested = True
            project.close_date = datetime.now()

        if donation.invested_amount >= donation.full_amount:
            donation.fully_invested = True
            donation.close_date = datetime.now()

        if project.fully_invested:
            i += 1
        if donation.fully_invested:
            j += 1

    return projects, donations