"""
Quantum Estate X — Unified Export Infrastructure Service.

Provides production-ready, standardized data exports across all platform modules:
- CSV Export: Excel-compatible UTF-8 with BOM, RFC 4180 escaping, nested dict flattener, and custom headers
- JSON Export: Indented, ISO datetime serialization, NaN/Inf sanitization, attachment disposition
- Print / HTML View Export: Executive printable report with print CSS (@media print), responsive tables, metadata banners, and page break rules
"""

from __future__ import annotations

import codecs
import csv
from datetime import date, datetime, timezone
import io
import json
import math
from typing import Any, Dict, List, Optional, Union
import numpy as np
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel


def sanitize_value_for_export(val: Any) -> Any:
    """Recursively converts datetimes, numpy types, NaNs, and Pydantic models to JSON/CSV safe primitives."""
    if val is None:
        return None
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    if isinstance(val, (float, np.floating)):
        if math.isnan(val) or math.isinf(val):
            return None
        return round(float(val), 6)
    if isinstance(val, (int, np.integer)):
        return int(val)
    if isinstance(val, (bool, np.bool_)):
        return bool(val)
    if isinstance(val, np.ndarray):
        return [sanitize_value_for_export(x) for x in val.tolist()]
    if isinstance(val, BaseModel):
        return sanitize_value_for_export(val.model_dump())
    if isinstance(val, dict):
        return {k: sanitize_value_for_export(v) for k, v in val.items()}
    if isinstance(val, (list, tuple, set)):
        return [sanitize_value_for_export(x) for x in val]
    return str(val)


def flatten_dictionary(
    d: Dict[str, Any],
    parent_key: str = "",
    sep: str = "_",
) -> Dict[str, Any]:
    """
    Flattens a nested dictionary into a single-level dictionary with compound keys.
    Lists of primitives are joined with semicolons.
    """
    items: List[tuple] = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else str(k)
        if isinstance(v, dict):
            items.extend(flatten_dictionary(v, new_key, sep=sep).items())
        elif isinstance(v, list):
            if v and isinstance(v[0], dict):
                # Flatten first element or serialize as JSON string
                items.append((new_key, json.dumps(sanitize_value_for_export(v))))
            else:
                items.append((new_key, "; ".join(str(sanitize_value_for_export(x)) for x in v)))
        else:
            clean_val = sanitize_value_for_export(v)
            items.append((new_key, "" if clean_val is None else clean_val))
    return dict(items)


def create_csv_response(
    rows: List[Dict[str, Any]],
    filename: str = "quantum_estate_x_export.csv",
    explicit_columns: Optional[List[str]] = None,
) -> Response:
    """
    Generates a UTF-8 with BOM encoded CSV response compatible with Microsoft Excel, LibreOffice, and Pandas.
    """
    if not filename.endswith(".csv"):
        filename = f"{filename}.csv"

    flattened_rows = [flatten_dictionary(r) for r in rows]

    if explicit_columns:
        headers = explicit_columns
    else:
        # Collect distinct ordered headers
        header_keys = []
        seen = set()
        for r in flattened_rows:
            for k in r.keys():
                if k not in seen:
                    seen.add(k)
                    header_keys.append(k)
        headers = header_keys or ["data"]

    stream = io.StringIO()
    writer = csv.DictWriter(
        stream,
        fieldnames=headers,
        quoting=csv.QUOTE_MINIMAL,
        extrasaction="ignore",
    )
    writer.writeheader()
    for row in flattened_rows:
        writer.writerow(row)

    # Prepend UTF-8 BOM (\xef\xbb\xbf)
    csv_bytes = codecs.BOM_UTF8 + stream.getvalue().encode("utf-8")

    return Response(
        content=csv_bytes,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-cache",
        },
    )


def create_json_response(
    data: Any,
    filename: str = "quantum_estate_x_export.json",
    indent: int = 2,
) -> Response:
    """
    Generates a cleanly formatted, sanitized JSON file response.
    """
    if not filename.endswith(".json"):
        filename = f"{filename}.json"

    sanitized = sanitize_value_for_export(data)
    json_str = json.dumps(sanitized, indent=indent, ensure_ascii=False, default=str)

    return Response(
        content=json_str.encode("utf-8"),
        media_type="application/json; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-cache",
        },
    )


def generate_printable_html_report(
    title: str,
    subtitle: str,
    metadata: Dict[str, Any],
    tables: List[Dict[str, Any]],
    notes: Optional[str] = None,
) -> str:
    """
    Renders an executive, publication-grade printable HTML report with print media CSS.
    Includes timestamps, metadata pills, multi-table rendering, and page-break optimization.
    """
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # Render metadata badges
    meta_html = ""
    for k, v in metadata.items():
        label = k.replace("_", " ").title()
        val_str = str(v)
        meta_html += f"""
        <div class="meta-item">
            <span class="meta-label">{label}</span>
            <span class="meta-value">{val_str}</span>
        </div>
        """

    # Render tables
    tables_html = ""
    for t_spec in tables:
        t_title = t_spec.get("title", "")
        t_headers = t_spec.get("headers", [])
        t_rows = t_spec.get("rows", [])

        th_html = "".join(f"<th>{h}</th>" for h in t_headers)
        tr_html = ""
        for row in t_rows:
            tds = "".join(f"<td>{cell}</td>" for cell in row)
            tr_html += f"<tr>{tds}</tr>"

        tables_html += f"""
        <div class="table-section">
            <h3 class="table-title">{t_title}</h3>
            <div class="table-wrapper">
                <table>
                    <thead><tr>{th_html}</tr></thead>
                    <tbody>{tr_html}</tbody>
                </table>
            </div>
        </div>
        """

    notes_html = ""
    if notes:
        notes_html = f"""
        <div class="notes-section">
            <h3>Executive Notes & Strategic Recommendations</h3>
            <p>{notes}</p>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} — Quantum Estate X Dossier</title>
    <style>
        :root {{
            --primary: #0284c7;
            --primary-dark: #0369a1;
            --surface: #ffffff;
            --surface-alt: #f8fafc;
            --border: #e2e8f0;
            --text-main: #0f172a;
            --text-muted: #64748b;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            color: var(--text-main);
            background: #f1f5f9;
            padding: 30px;
            font-size: 13px;
            line-height: 1.5;
        }}
        .report-card {{
            max-width: 1000px;
            margin: 0 auto;
            background: var(--surface);
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
            padding: 40px;
            border: 1px solid var(--border);
        }}
        .header {{
            border-bottom: 2px solid var(--primary);
            padding-bottom: 20px;
            margin-bottom: 25px;
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
        }}
        .header-title h1 {{
            font-size: 24px;
            font-weight: 700;
            color: var(--text-main);
            letter-spacing: -0.5px;
        }}
        .header-title p {{
            color: var(--text-muted);
            margin-top: 4px;
            font-size: 14px;
        }}
        .header-badge {{
            text-align: right;
            font-size: 11px;
            color: var(--text-muted);
        }}
        .brand-tag {{
            display: inline-block;
            background: #e0f2fe;
            color: #0369a1;
            padding: 3px 8px;
            border-radius: 4px;
            font-weight: 600;
            font-size: 11px;
            margin-bottom: 5px;
        }}
        .meta-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 12px;
            margin-bottom: 30px;
            background: var(--surface-alt);
            padding: 16px;
            border-radius: 6px;
            border: 1px solid var(--border);
        }}
        .meta-item {{ display: flex; flex-direction: column; }}
        .meta-label {{ font-size: 11px; color: var(--text-muted); text-transform: uppercase; font-weight: 600; }}
        .meta-value {{ font-size: 14px; font-weight: 600; color: var(--text-main); margin-top: 2px; }}
        .table-section {{ margin-bottom: 30px; page-break-inside: avoid; }}
        .table-title {{
            font-size: 15px;
            font-weight: 600;
            margin-bottom: 10px;
            color: var(--text-main);
            border-left: 3px solid var(--primary);
            padding-left: 8px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
            margin-top: 8px;
        }}
        th {{
            background: #f8fafc;
            color: #334155;
            text-align: left;
            padding: 8px 12px;
            font-weight: 600;
            border-bottom: 2px solid var(--border);
        }}
        td {{
            padding: 8px 12px;
            border-bottom: 1px solid var(--border);
        }}
        tr:nth-child(even) td {{ background: #fafafa; }}
        .notes-section {{
            margin-top: 20px;
            padding: 16px;
            background: #f0fdf4;
            border-left: 4px solid #16a34a;
            border-radius: 4px;
            font-size: 12px;
            line-height: 1.6;
        }}
        .notes-section h3 {{ color: #166534; font-size: 13px; margin-bottom: 6px; }}
        .footer {{
            margin-top: 40px;
            padding-top: 15px;
            border-top: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            color: var(--text-muted);
            font-size: 11px;
        }}
        @media print {{
            body {{ background: #fff; padding: 0; }}
            .report-card {{ box-shadow: none; border: none; padding: 10mm; max-width: 100%; }}
            .no-print {{ display: none; }}
            @page {{ margin: 12mm; size: A4; }}
        }}
    </style>
</head>
<body>
    <div class="report-card">
        <div class="header">
            <div class="header-title">
                <span class="brand-tag">QUANTUM ESTATE X PLATFORM</span>
                <h1>{title}</h1>
                <p>{subtitle}</p>
            </div>
            <div class="header-badge">
                <div>Generated: {now_iso}</div>
                <div style="margin-top: 4px; font-weight: 600; color: #0284c7;">CONFIDENTIAL / EXECUTIVE DOSSIER</div>
            </div>
        </div>

        <div class="meta-grid">
            {meta_html}
        </div>

        {tables_html}

        {notes_html}

        <div class="footer">
            <span>Quantum Estate X • Precision Infrastructure & Quantum Optimization Ecosystem</span>
            <span>Generated via Aer Simulation & Verified Classical Baselines</span>
        </div>
    </div>
</body>
</html>
"""
    return html


def create_html_report_response(
    title: str,
    subtitle: str,
    metadata: Dict[str, Any],
    tables: List[Dict[str, Any]],
    notes: Optional[str] = None,
    filename: str = "quantum_report.html",
) -> HTMLResponse:
    """Returns an inline printable HTML response (media_type='text/html')."""
    html = generate_printable_html_report(title, subtitle, metadata, tables, notes)
    return HTMLResponse(
        content=html,
        media_type="text/html; charset=utf-8",
        headers={
            "Content-Disposition": f'inline; filename="{filename}"',
            "Cache-Control": "no-cache",
        },
    )


def generate_pdf_report(
    title: str,
    subtitle: str,
    metadata: Dict[str, Any],
    tables: List[Dict[str, Any]],
    notes: Optional[str] = None,
) -> bytes:
    """
    Compiles a genuine, publication-grade binary PDF report using ReportLab.
    Returns raw PDF bytes starting with %PDF-1.4.
    """
    import io
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#475569"),
        spaceAfter=12,
    )
    section_title_style = ParagraphStyle(
        "SectionTitle",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=10,
        spaceAfter=6,
    )
    cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#334155"),
    )
    header_cell_style = ParagraphStyle(
        "TableHeaderCell",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.white,
        fontName="Helvetica-Bold",
    )
    notes_style = ParagraphStyle(
        "ReportNotes",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#334155"),
    )

    story = []

    # Title & Subtitle
    story.append(Paragraph(title, title_style))
    if subtitle:
        story.append(Paragraph(subtitle, subtitle_style))
    story.append(Spacer(1, 8))

    # Metadata Table
    if metadata:
        meta_data = []
        meta_items = list(metadata.items())
        for i in range(0, len(meta_items), 2):
            k1, v1 = meta_items[i]
            label1 = k1.replace("_", " ").title()
            col1 = f"<b>{label1}:</b> {v1}"
            col2 = ""
            if i + 1 < len(meta_items):
                k2, v2 = meta_items[i + 1]
                label2 = k2.replace("_", " ").title()
                col2 = f"<b>{label2}:</b> {v2}"
            meta_data.append([
                Paragraph(col1, cell_style),
                Paragraph(col2, cell_style),
            ])

        t_meta = Table(meta_data, colWidths=[270, 270])
        t_meta.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#E2E8F0")),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t_meta)
        story.append(Spacer(1, 12))

    # Data Tables
    for t_spec in tables:
        t_title = t_spec.get("title", "")
        t_headers = t_spec.get("headers", [])
        t_rows = t_spec.get("rows", [])

        if t_title:
            story.append(Paragraph(t_title, section_title_style))

        if t_headers or t_rows:
            table_content = []
            if t_headers:
                table_content.append([Paragraph(str(h), header_cell_style) for h in t_headers])
            for row in t_rows:
                table_content.append([Paragraph(str(cell), cell_style) for cell in row])

            num_cols = len(t_headers) if t_headers else (len(t_rows[0]) if t_rows else 1)
            col_width = 540.0 / max(1, num_cols)

            t_table = Table(table_content, colWidths=[col_width] * num_cols)
            t_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ]))
            story.append(t_table)
            story.append(Spacer(1, 10))

    # Notes
    if notes:
        story.append(Spacer(1, 6))
        story.append(Paragraph("<b>Executive Notes & Interpretation:</b>", section_title_style))
        story.append(Paragraph(notes, notes_style))

    doc.build(story)
    return buf.getvalue()


def create_pdf_response(
    title: str,
    subtitle: str,
    metadata: Dict[str, Any],
    tables: List[Dict[str, Any]],
    notes: Optional[str] = None,
    filename: str = "quantum_report.pdf",
) -> Response:
    """Returns an attachment binary PDF response (media_type='application/pdf')."""
    if not filename.endswith(".pdf"):
        filename = f"{filename}.pdf"
    pdf_bytes = generate_pdf_report(title, subtitle, metadata, tables, notes)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-cache",
        },
    )

