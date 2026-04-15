"""
Stock movement CRUD operations.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.stock_movement import MovementType, StockMovement
from app.schemas.stock_movement import StockMovementCreate


class StockMovementCRUD:

    @staticmethod
    async def create(db: AsyncSession, data: StockMovementCreate) -> StockMovement:
        movement = StockMovement(**data.model_dump())
        db.add(movement)
        await db.flush()
        await db.refresh(movement)
        return movement

    @staticmethod
    async def get_by_product(
        db: AsyncSession,
        product_id: int,
        *,
        limit: int = 50,
    ) -> list[StockMovement]:
        result = await db.execute(
            select(StockMovement)
            .where(StockMovement.product_id == product_id)
            .order_by(StockMovement.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_all(
        db: AsyncSession,
        *,
        movement_type: MovementType | None = None,
        limit: int = 100,
    ) -> list[StockMovement]:
        query = select(StockMovement).order_by(StockMovement.created_at.desc())
        if movement_type:
            query = query.where(StockMovement.movement_type == movement_type)
        result = await db.execute(query.limit(limit))
        return list(result.scalars().all())

    @staticmethod
    def compute_quantity_delta(movement_type: MovementType, quantity: int) -> int:
        """Return signed delta based on movement type."""
        if movement_type in (MovementType.INBOUND, MovementType.RETURN):
            return quantity
        elif movement_type == MovementType.OUTBOUND:
            return -quantity
        else:  # ADJUSTMENT — quantity is the absolute new value offset
            return quantity
