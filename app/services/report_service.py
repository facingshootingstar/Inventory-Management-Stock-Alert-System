"""
Report generation service — restock reports in JSON, Excel, and PDF.
"""

import logging
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.crud.product import ProductCRUD
from app.schemas.report import RestockReport, RestockReportItem

logger = logging.getLogger(__name__)
settings = get_settings()


async def generate_restock_report(db: AsyncSession) -> RestockReport:
    """Build a RestockReport from current inventory data."""
    low_stock = await ProductCRUD.get_low_stock_products(db)

    items: list[RestockReportItem] = []
    total_cost = 0.0

    for product in low_stock:
        estimated_cost = product.reorder_quantity * product.cost_price
        total_cost += estimated_cost
        items.append(
            RestockReportItem(
                product_id=product.id,
                sku=product.sku,
                name=product.name,
                current_quantity=product.quantity,
                low_stock_threshold=product.low_stock_threshold,
                reorder_quantity=product.reorder_quantity,
                supplier_name=product.supplier.name if product.supplier else None,
                supplier_email=product.supplier.contact_email if product.supplier else None,
                estimated_cost=estimated_cost,
            )
        )

    return RestockReport(
        generated_at=datetime.now(timezone.utc),
        total_items=len(items),
        total_estimated_cost=total_cost,
        items=items,
    )


def export_report_excel(report: RestockReport, output_dir: Path | None = None) -> Path:
    """Export restock report to a styled Excel workbook."""
    output_dir = output_dir or settings.report_path
    filepath = output_dir / f"restock_report_{report.generated_at:%Y%m%d_%H%M%S}.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.title = "Restock Report"

    # Styles
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="667EEA", end_color="764BA2", fill_type="solid")
    center = Alignment(horizontal="center", vertical="center")

    # Title row
    ws.merge_cells("A1:H1")
    ws["A1"] = f"Restock Report — Generated {report.generated_at:%Y-%m-%d %H:%M UTC}"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A1"].alignment = center

    # Summary row
    ws.merge_cells("A2:H2")
    ws["A2"] = (
        f"Total Items: {report.total_items}  |  "
        f"Estimated Restock Cost: ${report.total_estimated_cost:,.2f}"
    )
    ws["A2"].font = Font(size=11, italic=True)

    # Headers
    headers = [
        "SKU", "Product Name", "Current Qty", "Threshold",
        "Reorder Qty", "Supplier", "Supplier Email", "Est. Cost ($)",
    ]
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center

    # Data rows
    for row_idx, item in enumerate(report.items, start=5):
        ws.cell(row=row_idx, column=1, value=item.sku)
        ws.cell(row=row_idx, column=2, value=item.name)
        qty_cell = ws.cell(row=row_idx, column=3, value=item.current_quantity)
        if item.current_quantity <= 3:
            qty_cell.font = Font(bold=True, color="E74C3C")
        ws.cell(row=row_idx, column=4, value=item.low_stock_threshold)
        ws.cell(row=row_idx, column=5, value=item.reorder_quantity)
        ws.cell(row=row_idx, column=6, value=item.supplier_name or "N/A")
        ws.cell(row=row_idx, column=7, value=item.supplier_email or "N/A")
        ws.cell(row=row_idx, column=8, value=f"${item.estimated_cost:,.2f}")

    # Auto-width
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col) + 2
        ws.column_dimensions[col[0].column_letter].width = min(max_len, 35)

    wb.save(filepath)
    logger.info(f"Excel report saved: {filepath}")
    return filepath


def export_report_pdf(report: RestockReport, output_dir: Path | None = None) -> Path:
    """Export restock report to a professional PDF document."""
    output_dir = output_dir or settings.report_path
    filepath = output_dir / f"restock_report_{report.generated_at:%Y%m%d_%H%M%S}.pdf"

    doc = SimpleDocTemplate(str(filepath), pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        spaceAfter=12,
        textColor=colors.HexColor("#667EEA"),
    )
    elements.append(Paragraph("📦 Restock Report", title_style))
    elements.append(
        Paragraph(
            f"Generated: {report.generated_at:%Y-%m-%d %H:%M UTC}  |  "
            f"Items: {report.total_items}  |  "
            f"Est. Cost: ${report.total_estimated_cost:,.2f}",
            styles["Normal"],
        )
    )
    elements.append(Spacer(1, 20))

    # Table
    table_data = [["SKU", "Product", "Qty", "Threshold", "Reorder", "Supplier", "Est. Cost"]]
    for item in report.items:
        table_data.append([
            item.sku,
            item.name[:30],
            str(item.current_quantity),
            str(item.low_stock_threshold),
            str(item.reorder_quantity),
            (item.supplier_name or "N/A")[:20],
            f"${item.estimated_cost:,.2f}",
        ])

    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#667EEA")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8F9FA")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
            ("TOPPADDING", (0, 1), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
            ("ALIGN", (2, 0), (4, -1), "CENTER"),
            ("ALIGN", (6, 0), (6, -1), "RIGHT"),
        ])
    )
    elements.append(table)

    doc.build(elements)
    logger.info(f"PDF report saved: {filepath}")
    return filepath
