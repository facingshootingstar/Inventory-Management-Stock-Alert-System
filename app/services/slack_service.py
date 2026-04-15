"""
Slack notification service via incoming webhooks.
"""

import logging

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


async def send_slack_alert(message: str, blocks: list[dict] | None = None) -> bool:
    """
    Post a message to Slack via webhook.

    Returns True on success, False on failure.
    """
    if not settings.SLACK_WEBHOOK_URL or "YOUR" in settings.SLACK_WEBHOOK_URL:
        logger.warning("Slack webhook not configured — skipping notification.")
        return False

    payload: dict = {"text": message}
    if blocks:
        payload["blocks"] = blocks

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(settings.SLACK_WEBHOOK_URL, json=payload)
            resp.raise_for_status()
        logger.info("Slack notification sent successfully.")
        return True
    except Exception:
        logger.exception("Failed to send Slack notification")
        return False


def build_low_stock_slack_blocks(products: list[dict]) -> tuple[str, list[dict]]:
    """Build Slack Block Kit message for low-stock alerts."""
    fallback = f"🚨 Low Stock Alert — {len(products)} item(s) need restocking"

    blocks: list[dict] = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": "📦 Low Stock Alert",
                "emoji": True,
            },
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*{len(products)} product(s)* are below their reorder threshold.",
            },
        },
        {"type": "divider"},
    ]

    for p in products:
        emoji = "🔴" if p["quantity"] <= 3 else "🟡"
        blocks.append(
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*SKU:* {p['sku']}"},
                    {"type": "mrkdwn", "text": f"*Product:* {p['name']}"},
                    {"type": "mrkdwn", "text": f"{emoji} *Qty:* {p['quantity']}"},
                    {"type": "mrkdwn", "text": f"*Threshold:* {p['threshold']}"},
                ],
            }
        )

    blocks.append(
        {
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": "Inventory Management & Stock Alert System — Automated Notification",
                }
            ],
        }
    )

    return fallback, blocks
