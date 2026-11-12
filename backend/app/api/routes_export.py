"""
Quantum Estate X — Shared Export API Endpoints.

Provides generic CSV, JSON, and Printable Report generation endpoints
for arbitrary structured payloads from frontend clients.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Body, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.export_service import (
    create_csv_response,
    create_html_report_response,
    create_json_response,
    create_pdf_response,
)

router = APIRouter(prefix="/api/export", tags=["Export"])


class GenericCSVExportRequest(BaseModel):
    filename: Optional[str] = Field(default="export.csv", description="Target filename")
    rows: List[Dict[str, Any]] = Field(..., description="List of dictionaries representing rows")
    columns: Optional[List[str]] = Field(default=None, description="Explicit column ordering")


class GenericJSONExportRequest(BaseModel):
    filename: Optional[str] = Field(default="export.json", description="Target filename")
    data: Any = Field(..., description="Any JSON-serializable structure")
    indent: int = Field(default=2, ge=0, le=8)


class GenericReportExportRequest(BaseModel):
    title: str = Field(..., description="Report main title")
    subtitle: Optional[str] = Field(default="", description="Report subtitle")
    filename: Optional[str] = Field(default="report.html", description="Target filename")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Key-value summary pairs")
    tables: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of table specs containing title, headers, and rows",
    )
    notes: Optional[str] = Field(default=None, description="Executive notes or conclusion")


@router.post("/csv", summary="Export Data to CSV (UTF-8 BOM)")
async def export_csv(req: GenericCSVExportRequest):
    """Generates an RFC 4180 and Excel-compatible UTF-8 BOM CSV download."""
    if not req.rows:
        raise HTTPException(status_code=400, detail="Cannot export empty dataset to CSV.")
    return create_csv_response(
        rows=req.rows,
        filename=req.filename or "export.csv",
        explicit_columns=req.columns,
    )


@router.post("/json", summary="Export Data to Formatted JSON")
async def export_json(req: GenericJSONExportRequest):
    """Generates an indented, formatted JSON download with sanitized types."""
    return create_json_response(
        data=req.data,
        filename=req.filename or "export.json",
        indent=req.indent,
    )


@router.post("/report-html", summary="Export Data to Print/PDF-ready HTML")
async def export_report_html(req: GenericReportExportRequest):
    """Generates an executive-formatted, printable HTML view optimized for browser printing."""
    return create_html_report_response(
        title=req.title,
        subtitle=req.subtitle or "",
        metadata=req.metadata,
        tables=req.tables,
        notes=req.notes,
        filename=req.filename or "report.html",
    )


@router.post("/pdf", summary="Export Data to Genuine Binary PDF")
async def export_pdf(req: GenericReportExportRequest):
    """Generates a genuine binary PDF (%PDF-1.4) download compiled with ReportLab."""
    pdf_filename = req.filename or "report.pdf"
    if not pdf_filename.endswith(".pdf"):
        pdf_filename = f"{pdf_filename}.pdf"
    return create_pdf_response(
        title=req.title,
        subtitle=req.subtitle or "",
        metadata=req.metadata,
        tables=req.tables,
        notes=req.notes,
        filename=pdf_filename,
    )

