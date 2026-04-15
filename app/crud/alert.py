"""
Alert CRUD operations.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert, AlertChannel, AlertSeverity


class AlertCRUD:

    @staticmethod
    async def create(
        db: AsyncSession,
        *,
        product_id: int,
        severity: AlertSeverity,
        channel: AlertChannel,
        message: str,
    ) -> Alert:
        alert = Alert(
            product_id=product_id,
            severity=severity,
            channel=channel,
            message=message,
        )
        db.add(alert)
        await db.flush()
        await db.refresh(alert)
        return alert

    @staticmethod
    async def get_unresolved(db: AsyncSession) -> list[Alert]:
        result = await db.execute(
            select(Alert)
            .where(Alert.is_resolved == False)  # noqa: E712
            .order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_by_product(db: AsyncSession, product_id: int) -> list[Alert]:
        result = await db.execute(
            select(Alert)
            .where(Alert.product_id == product_id)
            .order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def resolve(db: AsyncSession, alert: Alert) -> Alert:
        alert.is_resolved = True
        await db.flush()
        await db.refresh(alert)
        return alert

    @staticmethod
    async def resolve_by_product(db: AsyncSession, product_id: int) -> int:
        """Resolve all unresolved alerts for a product. Returns count resolved."""
        alerts = await db.execute(
            select(Alert).where(
                Alert.product_id == product_id,
                Alert.is_resolved == False,  # noqa: E712
            )
        )
        count = 0
        for alert in alerts.scalars().all():
            alert.is_resolved = True
            count += 1
        await db.flush()
        return count
