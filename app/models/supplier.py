"""
Supplier model — vendor / supplier contact info.
"""

from typing import TYPE_CHECKING, List

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.product import Product


class Supplier(Base, TimestampMixin):
    __tablename__ = "suppliers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False, index=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    lead_time_days: Mapped[int] = mapped_column(default=7)

    # Relationships
    products: Mapped[List["Product"]] = relationship(back_populates="supplier", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Supplier id={self.id} name={self.name!r}>"
