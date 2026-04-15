"""
StockMovement model — tracks every inventory change.
"""

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.product import Product


class MovementType(str, enum.Enum):
    INBOUND = "inbound"       # Purchase / restock
    OUTBOUND = "outbound"     # Sale / consumption
    ADJUSTMENT = "adjustment" # Manual correction
    RETURN = "return"         # Customer return


class StockMovement(Base, TimestampMixin):
    __tablename__ = "stock_movements"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True)
    movement_type: Mapped[MovementType] = mapped_column(
        Enum(MovementType), nullable=False
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    reference: Mapped[str | None] = mapped_column(String(200), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Relationships
    product: Mapped["Product"] = relationship(back_populates="stock_movements")

    def __repr__(self) -> str:
        return (
            f"<StockMovement id={self.id} type={self.movement_type.value} "
            f"product_id={self.product_id} qty={self.quantity}>"
        )
