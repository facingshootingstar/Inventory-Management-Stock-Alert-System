"""
Supplier schemas.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class SupplierBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    contact_email: str | None = None
    contact_phone: str | None = None
    address: str | None = None
    lead_time_days: int = Field(ge=0, default=7)


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    contact_email: str | None = None
    contact_phone: str | None = None
    address: str | None = None
    lead_time_days: int | None = Field(None, ge=0)


class SupplierRead(SupplierBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
