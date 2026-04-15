"""
Stock movement schemas.
"""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.stock_movement import MovementType


class StockMovementCreate(BaseModel):
    product_id: int
    movement_type: MovementType
    quantity: int = Field(..., gt=0)
    reference: str | None = None
    notes: str | None = None


class StockMovementRead(BaseModel):
    id: int
    product_id: int
    movement_type: MovementType
    quantity: int
    reference: str | None
    notes: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
