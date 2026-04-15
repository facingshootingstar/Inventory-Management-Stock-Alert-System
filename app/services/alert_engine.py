"""
Alert engine — scans inventory and dispatches notifications.
"""

import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.alert import AlertCRUD
from app.crud.product import ProductCRUD
from app.models.alert import AlertChannel, AlertSeverity
from app.services.email_service import build_low_stock_email, send_email
from app.services.slack_service import build_low_stock_slack_blocks, send_slack_alert

logger = logging.getLogger(__name__)


async def check_and_alert(db: AsyncSession) -> dict:
    """
    Scan all products for low stock, create alert records,
    and dispatch email / Slack notifications.

    Returns a summary dict with counts.
    """
    low_stock_products = await ProductCRUD.get_low_stock_products(db)

    if not low_stock_products:
        logger.info("All stock levels are healthy.")
        return {"checked": True, "alerts_created": 0}

    # Build product data dicts for notification templates
    product_data = []
    alerts_created = 0

    for product in low_stock_products:
        severity = (
            AlertSeverity.CRITICAL
            if product.is_critical_stock
            else AlertSeverity.LOW
        )

        message = (
            f"{'⛔ CRITICAL' if severity == AlertSeverity.CRITICAL else '⚠️ LOW'}: "
            f"{product.name} (SKU: {product.sku}) — "
            f"Qty: {product.quantity}, Threshold: {product.low_stock_threshold}"
        )

        # Create alert record
        await AlertCRUD.create(
            db,
            product_id=product.id,
            severity=severity,
            channel=AlertChannel.BOTH,
            message=message,
        )
        alerts_created += 1

        product_data.append(
            {
                "sku": product.sku,
                "name": product.name,
                "quantity": product.quantity,
                "threshold": product.low_stock_threshold,
                "supplier": product.supplier.name if product.supplier else "N/A",
            }
        )

    # Dispatch notifications
    email_subject, email_html = build_low_stock_email(product_data)
    await send_email(
        to_addresses=["inventory-team@example.com"],
        subject=email_subject,
        html_body=email_html,
    )

    slack_text, slack_blocks = build_low_stock_slack_blocks(product_data)
    await send_slack_alert(slack_text, slack_blocks)

    logger.info(f"Alert check complete: {alerts_created} alert(s) created.")
    return {"checked": True, "alerts_created": alerts_created, "products": product_data}
