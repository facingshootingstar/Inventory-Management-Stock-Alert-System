"""
Alert model — records generated low-stock and critical-stock alerts.
"""

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.product import Product


class AlertSeverity(str, enum.Enum):
    LOW = "low"
    CRITICAL = "critical"


class AlertChannel(str, enum.Enum):
    EMAIL = "email"
    SLACK = "slack"
    BOTH = "both"


class Alert(Base, TimestampMixin):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True)
    severity: Mapped[AlertSeverity] = mapped_column(Enum(AlertSeverity), nullable=False)
    channel: Mapped[AlertChannel] = mapped_column(
        Enum(AlertChannel), default=AlertChannel.BOTH
    )
    message: Mapped[str] = mapped_column(String(1000), nullable=False)
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    product: Mapped["Product"] = relationship(back_populates="alerts")

    def __repr__(self) -> str:
        return (
            f"<Alert id={self.id} severity={self.severity.value} "
            f"product_id={self.product_id} resolved={self.is_resolved}>"
        )
