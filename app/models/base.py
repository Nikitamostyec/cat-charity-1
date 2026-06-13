from datetime import datetime

from sqlalchemy import Column, Integer, Boolean, DateTime, CheckConstraint

from app.core.db import Base


class BaseModel(Base):
    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)
    invested_amount = Column(Integer, default=0)
    fully_invested = Column(Boolean, default=False)
    create_date = Column(DateTime, default=datetime.now)
    close_date = Column(DateTime, nullable=True)
    full_amount = Column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint('invested_amount >= 0',
                        name='check_invested_amount_positive'),
        CheckConstraint('full_amount >= invested_amount',
                        name='check_full_amount_ge_invested'),
    )

    def repr(self) -> str:
        """Отладочное представление модели."""
        return (
            f"id={self.id}, "
            f"name={getattr(self, 'name', 'N/A')}, "
            f"full_amount={getattr(self, 'full_amount', 'N/A')}, "
            f"invested_amount={self.invested_amount}, "
            f"fully_invested={self.fully_invested})>"
        )
