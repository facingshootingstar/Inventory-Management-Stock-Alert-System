"""
Supplier CRUD operations.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.supplier import Supplier
from app.schemas.supplier import SupplierCreate, SupplierUpdate


class SupplierCRUD:

    @staticmethod
    async def create(db: AsyncSession, data: SupplierCreate) -> Supplier:
        supplier = Supplier(**data.model_dump())
        db.add(supplier)
        await db.flush()
        await db.refresh(supplier)
        return supplier

    @staticmethod
    async def get_by_id(db: AsyncSession, supplier_id: int) -> Supplier | None:
        result = await db.execute(select(Supplier).where(Supplier.id == supplier_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_all(db: AsyncSession) -> list[Supplier]:
        result = await db.execute(select(Supplier).order_by(Supplier.name))
        return list(result.scalars().all())

    @staticmethod
    async def update(db: AsyncSession, supplier: Supplier, data: SupplierUpdate) -> Supplier:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(supplier, field, value)
        await db.flush()
        await db.refresh(supplier)
        return supplier

    @staticmethod
    async def delete(db: AsyncSession, supplier: Supplier) -> None:
        await db.delete(supplier)
        await db.flush()
