"""
Alert schemas.
"""

from datetime import datetime

from pydantic import BaseModel

from app.models.alert import AlertChannel, AlertSeverity


class AlertRead(BaseModel):
    id: int
    product_id: int
    severity: AlertSeverity
    channel: AlertChannel
    message: str
    is_resolved: bool
    created_at: datetime

    model_config = {"from_attributes": True}
