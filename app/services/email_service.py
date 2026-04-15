"""
Email notification service via SMTP.
"""

import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


async def send_email(
    to_addresses: list[str],
    subject: str,
    html_body: str,
    text_body: str | None = None,
) -> bool:
    """
    Send an email via SMTP asynchronously.

    Returns True on success, False on failure.
    """
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.warning("SMTP credentials not configured — skipping email.")
        return False

    msg = MIMEMultipart("alternative")
    msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
    msg["To"] = ", ".join(to_addresses)
    msg["Subject"] = subject

    if text_body:
        msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    try:
        await aiosmtplib.send(
            msg,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            use_tls=False,
            start_tls=settings.SMTP_TLS,
        )
        logger.info(f"Email sent to {to_addresses} — subject: {subject}")
        return True
    except Exception:
        logger.exception("Failed to send email")
        return False


def build_low_stock_email(products: list[dict]) -> tuple[str, str]:
    """Build subject and HTML body for a low-stock alert email."""
    subject = f"🚨 Low Stock Alert — {len(products)} item(s) need attention"

    rows = ""
    for p in products:
        severity_color = "#e74c3c" if p["quantity"] <= 3 else "#f39c12"
        rows += f"""
        <tr>
            <td style="padding: 8px; border-bottom: 1px solid #eee;">{p['sku']}</td>
            <td style="padding: 8px; border-bottom: 1px solid #eee;">{p['name']}</td>
            <td style="padding: 8px; border-bottom: 1px solid #eee; color: {severity_color}; font-weight: bold;">
                {p['quantity']}
            </td>
            <td style="padding: 8px; border-bottom: 1px solid #eee;">{p['threshold']}</td>
            <td style="padding: 8px; border-bottom: 1px solid #eee;">{p.get('supplier', 'N/A')}</td>
        </tr>
        """

    html_body = f"""
    <html>
    <body style="font-family: 'Segoe UI', Arial, sans-serif; color: #333; max-width: 700px;">
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 20px 30px; border-radius: 8px 8px 0 0;">
            <h2 style="color: white; margin: 0;">📦 Inventory Alert</h2>
            <p style="color: rgba(255,255,255,0.85); margin: 5px 0 0;">
                {len(products)} product(s) are below their reorder threshold.
            </p>
        </div>
        <table style="width: 100%; border-collapse: collapse; margin-top: 0;">
            <thead>
                <tr style="background: #f8f9fa;">
                    <th style="padding: 10px 8px; text-align: left;">SKU</th>
                    <th style="padding: 10px 8px; text-align: left;">Product</th>
                    <th style="padding: 10px 8px; text-align: left;">Qty</th>
                    <th style="padding: 10px 8px; text-align: left;">Threshold</th>
                    <th style="padding: 10px 8px; text-align: left;">Supplier</th>
                </tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>
        <div style="padding: 15px 30px; background: #f8f9fa; border-radius: 0 0 8px 8px;
                    font-size: 13px; color: #888;">
            Inventory Management &amp; Stock Alert System — Automated Notification
        </div>
    </body>
    </html>
    """

    return subject, html_body
