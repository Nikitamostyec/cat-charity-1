from app.crud.base import CRUDBase
from app.models.donation import Donation


class CRUDDonation(CRUDBase):
    def __init__(self):
        super().__init__(Donation)


donation_crud = CRUDDonation()
