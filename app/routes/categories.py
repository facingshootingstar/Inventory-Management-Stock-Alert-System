"""
Category routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.category import CategoryCRUD
from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from app.services.auth import get_current_user

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post("/", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    data: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    return await CategoryCRUD.create(db, data)


@router.get("/", response_model=list[CategoryRead])
async def list_categories(
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    return await CategoryCRUD.get_all(db)


@router.get("/{category_id}", response_model=CategoryRead)
async def get_category(
    category_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    cat = await CategoryCRUD.get_by_id(db, category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    return cat


@router.patch("/{category_id}", response_model=CategoryRead)
async def update_category(
    category_id: int,
    data: CategoryUpdate,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    cat = await CategoryCRUD.get_by_id(db, category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    return await CategoryCRUD.update(db, cat, data)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    cat = await CategoryCRUD.get_by_id(db, category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    await CategoryCRUD.delete(db, cat)
