"""
Report routes — generate and download restock reports.
"""

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.report import RestockReport
from app.services.auth import get_current_user
from app.services.report_service import (
    export_report_excel,
    export_report_pdf,
    generate_restock_report,
)

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/restock", response_model=RestockReport)
async def get_restock_report(
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Generate and return a restock report as JSON."""
    return await generate_restock_report(db)


@router.get("/restock/excel")
async def download_restock_excel(
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Generate and download a restock report as an Excel file."""
    report = await generate_restock_report(db)
    filepath = export_report_excel(report)
    return FileResponse(
        path=str(filepath),
        filename=filepath.name,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@router.get("/restock/pdf")
async def download_restock_pdf(
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Generate and download a restock report as a PDF file."""
    report = await generate_restock_report(db)
    filepath = export_report_pdf(report)
    return FileResponse(
        path=str(filepath),
        filename=filepath.name,
        media_type="application/pdf",
    )
