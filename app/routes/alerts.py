"""
Alert routes — view, resolve, and trigger manual stock checks.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.alert import AlertCRUD
from app.database import get_db
from app.schemas.alert import AlertRead
from app.services.alert_engine import check_and_alert
from app.services.auth import get_current_user

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("/", response_model=list[AlertRead])
async def get_unresolved_alerts(
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Get all unresolved alerts."""
    return await AlertCRUD.get_unresolved(db)


@router.get("/product/{product_id}", response_model=list[AlertRead])
async def get_product_alerts(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Get all alerts for a specific product."""
    return await AlertCRUD.get_by_product(db, product_id)


@router.patch("/{alert_id}/resolve", response_model=AlertRead)
async def resolve_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Manually resolve an alert."""
    from sqlalchemy import select
    from app.models.alert import Alert

    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return await AlertCRUD.resolve(db, alert)


@router.post("/check-now")
async def trigger_stock_check(
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Manually trigger an immediate stock level check and alert dispatch."""
    result = await check_and_alert(db)
    return result
