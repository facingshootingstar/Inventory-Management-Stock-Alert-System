"""
Stock movement routes — record inbound, outbound, adjustments, and returns.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.alert import AlertCRUD
from app.crud.product import ProductCRUD
from app.crud.stock_movement import StockMovementCRUD
from app.database import get_db
from app.models.stock_movement import MovementType
from app.schemas.stock_movement import StockMovementCreate, StockMovementRead
from app.services.auth import get_current_user

router = APIRouter(prefix="/stock-movements", tags=["Stock Movements"])


@router.post("/", response_model=StockMovementRead, status_code=status.HTTP_201_CREATED)
async def create_movement(
    data: StockMovementCreate,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """
    Record a stock movement and adjust product quantity accordingly.

    - INBOUND / RETURN → adds to quantity
    - OUTBOUND → subtracts from quantity
    - ADJUSTMENT → adds signed delta
    """
    product = await ProductCRUD.get_by_id(db, data.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Compute delta
    delta = StockMovementCRUD.compute_quantity_delta(data.movement_type, data.quantity)

    # Validate outbound doesn't go negative
    if data.movement_type == MovementType.OUTBOUND and product.quantity + delta < 0:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient stock. Available: {product.quantity}, Requested: {data.quantity}",
        )

    # Apply
    movement = await StockMovementCRUD.create(db, data)
    await ProductCRUD.adjust_quantity(db, product, delta)

    # Auto-resolve alerts if stock is now above threshold
    if product.quantity > product.low_stock_threshold:
        await AlertCRUD.resolve_by_product(db, product.id)

    return movement


@router.get("/product/{product_id}", response_model=list[StockMovementRead])
async def get_product_movements(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Get stock movement history for a specific product."""
    product = await ProductCRUD.get_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return await StockMovementCRUD.get_by_product(db, product_id)


@router.get("/", response_model=list[StockMovementRead])
async def list_movements(
    movement_type: MovementType | None = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """List recent stock movements with optional type filter."""
    return await StockMovementCRUD.get_all(db, movement_type=movement_type, limit=limit)
