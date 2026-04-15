"""
Product model — core inventory item.
"""

from typing import TYPE_CHECKING, List

from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.alert import Alert
    from app.models.category import Category
    from app.models.stock_movement import StockMovement
    from app.models.supplier import Supplier


class Product(Base, TimestampMixin):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    sku: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    cost_price: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    low_stock_threshold: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    reorder_quantity: Mapped[int] = mapped_column(Integer, default=50, nullable=False)

    location: Mapped[str | None] = mapped_column(String(100), nullable=True)
    barcode: Mapped[str | None] = mapped_column(String(100), nullable=True, unique=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Foreign keys
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"), nullable=True)
    supplier_id: Mapped[int | None] = mapped_column(ForeignKey("suppliers.id"), nullable=True)

    # Relationships
    category: Mapped["Category | None"] = relationship(back_populates="products", lazy="selectin")
    supplier: Mapped["Supplier | None"] = relationship(back_populates="products", lazy="selectin")
    stock_movements: Mapped[List["StockMovement"]] = relationship(
        back_populates="product", lazy="selectin"
    )
    alerts: Mapped[List["Alert"]] = relationship(back_populates="product", lazy="selectin")

    @property
    def is_low_stock(self) -> bool:
        return self.quantity <= self.low_stock_threshold

    @property
    def is_critical_stock(self) -> bool:
        return self.quantity <= 3

    @property
    def stock_value(self) -> float:
        return self.quantity * self.cost_price

    def __repr__(self) -> str:
        return f"<Product id={self.id} sku={self.sku!r} qty={self.quantity}>"
