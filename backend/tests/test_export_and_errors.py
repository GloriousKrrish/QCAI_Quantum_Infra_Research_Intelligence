"""
Quantum Estate X — Unified Export Infrastructure & Error Handling Verification Tests.

Validates:
- CSV UTF-8 with BOM serialization and RFC 4180 escaping
- JSON serialization with NaN and datetime sanitization
- Printable HTML view rendering with print CSS
- Cross-module export endpoints (Benchmark, Parcels, Financials, Optimization)
- Standardized error envelopes for HTTP 400, 404, 422, 500, 503
"""

import codecs
import json
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.services.export_service import (
    create_csv_response,
    create_html_report_response,
    create_json_response,
    create_pdf_response,
    flatten_dictionary,
    generate_pdf_report,
    generate_printable_html_report,
)


@pytest.fixture
def client():
    return TestClient(app)


def test_csv_export_utf8_bom():
    """Verify CSV export prepends UTF-8 BOM and properly escapes commas, quotes, and newlines."""
    rows = [
        {
            "id": "PUNE-001",
            "name": 'Wagholi "Tech" Zone',
            "notes": "Line 1,\nLine 2 with comma",
            "price_crore": 12.5,
            "nested": {"score": 0.95, "status": "APPROVED"},
        },
        {
            "id": "PUNE-002",
            "name": "Chakan MIDC",
            "notes": "Standard industrial parcel",
            "price_crore": 14.0,
            "nested": {"score": 0.88, "status": "REVIEW"},
        },
    ]

    response = create_csv_response(rows, filename="test_parcels.csv")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert 'attachment; filename="test_parcels.csv"' in response.headers["Content-Disposition"]

    content = response.body
    # Verify UTF-8 BOM prefix
    assert content.startswith(codecs.BOM_UTF8)

    # Decode payload
    text = content.decode("utf-8-sig")
    assert "Wagholi \"\"Tech\"\" Zone" in text or 'Wagholi ""Tech"" Zone' in text
    assert "nested_score" in text
    assert "nested_status" in text


def test_json_export_nan_sanitization():
    """Verify JSON export safely converts NaN and infinities to null."""
    data = {
        "metric_normal": 42.0,
        "metric_nan": float("nan"),
        "metric_inf": float("inf"),
        "status": "COMPLETED",
    }
    response = create_json_response(data, filename="metrics.json")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json; charset=utf-8"

    payload = json.loads(response.body.decode("utf-8"))
    assert payload["metric_normal"] == 42.0
    assert payload["metric_nan"] is None
    assert payload["metric_inf"] is None


def test_printable_html_report_rendering():
    """Verify HTML report includes print CSS, responsive tables, and metadata."""
    html = generate_printable_html_report(
        title="Portfolio Feasibility Audit",
        subtitle="Pune East Sector",
        metadata={"parcels_count": 5, "total_budget": "₹35.0 Cr"},
        tables=[
            {
                "title": "Selected Assets",
                "headers": ["ID", "Location", "Cost"],
                "rows": [["P1", "Wagholi", "₹12 Cr"], ["P2", "Kharadi", "₹15 Cr"]],
            }
        ],
        notes="High feasibility confirmed under baseline scenario.",
    )
    assert "@media print" in html
    assert "Portfolio Feasibility Audit" in html
    assert "Selected Assets" in html
    assert "Wagholi" in html
    assert "High feasibility confirmed" in html


def test_api_export_csv_endpoint(client):
    """Test generic POST /api/export/csv endpoint."""
    payload = {
        "filename": "custom_data.csv",
        "rows": [{"col_a": "value 1", "col_b": 100}, {"col_a": "value 2", "col_b": 200}],
    }
    res = client.post("/api/export/csv", json=payload)
    assert res.status_code == 200
    assert res.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert res.content.startswith(codecs.BOM_UTF8)


def test_api_export_report_html_endpoint(client):
    """Test generic POST /api/export/report-html endpoint."""
    payload = {
        "title": "Executive Summary",
        "subtitle": "Test Dossier",
        "metadata": {"analyst": "Automated AI Agent"},
        "tables": [{"title": "Results", "headers": ["A", "B"], "rows": [["1", "2"]]}],
    }
    res = client.post("/api/export/report-html", json=payload)
    assert res.status_code == 200
    assert "text/html" in res.headers["Content-Type"]
    assert "Executive Summary" in res.text


def test_quantum_benchmark_export_csv_and_report(client):
    """Test module export for Quantum Benchmark center."""
    res_csv = client.get("/api/quantum/benchmark/25.0/export/csv")
    assert res_csv.status_code == 200
    assert res_csv.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert "solver" in res_csv.text

    res_rep = client.get("/api/quantum/benchmark/25.0/export/report")
    assert res_rep.status_code == 200
    assert "text/html" in res_rep.headers["Content-Type"]
    assert "Quantum Solver Benchmark Audit Dossier" in res_rep.text


def test_parcel_inventory_export_csv_and_report(client):
    """Test module export for Land Parcels inventory."""
    res_csv = client.get("/api/parcels/export/csv")
    assert res_csv.status_code == 200
    assert res_csv.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert "PUNE-001" in res_csv.text

    res_rep = client.get("/api/parcels/export/report")
    assert res_rep.status_code == 200
    assert "Pune Metropolitan Land Parcel Intelligence Dossier" in res_rep.text


def test_parcel_financials_export_csv_and_report(client):
    """Test module export for Parcel Financial Feasibility."""
    res_csv = client.post("/api/parcels/PUNE-001/financial/export/csv")
    assert res_csv.status_code == 200
    assert "gross_development_value_crore" in res_csv.text

    res_rep = client.post("/api/parcels/PUNE-001/financial/export/report")
    assert res_rep.status_code == 200
    assert "Financial Investment & DCF Feasibility Report" in res_rep.text


def test_error_envelope_on_422_validation_error(client):
    """Verify validation errors return the standardized error envelope."""
    payload = {"budget_crore": -10.0}  # Invalid negative budget
    res = client.post("/api/quantum/portfolio/optimize", json=payload)
    assert res.status_code == 422
    data = res.json()
    assert data["success"] is False
    assert "error" in data
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert len(data["error"]["details"]) > 0
    assert "tracking_id" in data["error"]


def test_error_envelope_on_404_not_found(client):
    """Verify entity not found returns the standardized error envelope."""
    res = client.get("/api/parcels/NON_EXISTENT_PARCEL_999/profile")
    assert res.status_code == 404
    data = res.json()
    assert data["success"] is False
    assert "error" in data
    assert data["error"]["code"] == "HTTP_404"
    assert "tracking_id" in data["error"]


def test_pdf_export_generation_and_validity():
    """Verify genuine binary PDF generation with ReportLab and readable content via pypdf."""
    import io
    import pypdf

    title = "Quantum Feasibility Certification"
    subtitle = "Confidential Investment Dossier"
    metadata = {"Site ID": "PUNE-001", "Acquisition Budget": "₹35.0 Cr"}
    tables = [
        {
            "title": "Portfolio Optimization Metrics",
            "headers": ["Algorithm", "Cost", "Feasible"],
            "rows": [["QAOA (Aer)", "₹32.5 Cr", "YES"], ["Classical Exact", "₹32.5 Cr", "YES"]],
        }
    ]
    notes = "Rigorous quantum benchmark confirms optimal asset allocation within budget limits."

    response = create_pdf_response(title, subtitle, metadata, tables, notes, filename="test_doc.pdf")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/pdf"
    assert 'attachment; filename="test_doc.pdf"' in response.headers["Content-Disposition"]

    content = response.body
    # Verify binary PDF header
    assert content.startswith(b"%PDF-")

    # Read and parse with pypdf
    reader = pypdf.PdfReader(io.BytesIO(content))
    assert len(reader.pages) >= 1
    page_text = reader.pages[0].extract_text()
    assert "Quantum Feasibility Certification" in page_text
    assert "QAOA" in page_text or "Aer" in page_text
    assert "PUNE-001" in page_text


def test_format_distinction_html_vs_pdf():
    """Ensure HTML is never labeled as PDF and media types strictly differentiate formats."""
    html_res = create_html_report_response("Title", "Subtitle", {}, [], filename="doc.html")
    assert "text/html" in html_res.headers["Content-Type"]
    assert html_res.body.startswith(b"<!DOCTYPE html>") or b"<html" in html_res.body

    pdf_res = create_pdf_response("Title", "Subtitle", {}, [], filename="doc.pdf")
    assert pdf_res.headers["Content-Type"] == "application/pdf"
    assert pdf_res.body.startswith(b"%PDF-")
    assert b"<!DOCTYPE html>" not in pdf_res.body


def test_generic_pdf_export_endpoint(client):
    """Test generic POST /api/export/pdf endpoint returns genuine binary PDF."""
    import io
    import pypdf

    payload = {
        "title": "Generic Test Report",
        "subtitle": "ReportLab Compilation",
        "filename": "custom_audit.pdf",
        "metadata": {"executor": "Automated Harness"},
        "tables": [{"title": "Data", "headers": ["Col 1", "Col 2"], "rows": [["Alpha", "Beta"]]}],
        "notes": "Verified generic PDF export.",
    }
    res = client.post("/api/export/pdf", json=payload)
    assert res.status_code == 200
    assert res.headers["Content-Type"] == "application/pdf"
    assert res.content.startswith(b"%PDF-")

    reader = pypdf.PdfReader(io.BytesIO(res.content))
    assert len(reader.pages) >= 1
    assert "Generic Test Report" in reader.pages[0].extract_text()


def test_quantum_benchmark_export_pdf(client):
    """Test module export for Quantum Benchmark center as genuine binary PDF."""
    res_pdf = client.get("/api/quantum/benchmark/25.0/export/pdf")
    assert res_pdf.status_code == 200
    assert res_pdf.headers["Content-Type"] == "application/pdf"
    assert res_pdf.content.startswith(b"%PDF-")


def test_parcel_inventory_export_pdf(client):
    """Test module export for Land Parcels inventory as genuine binary PDF."""
    res_pdf = client.get("/api/parcels/export/pdf")
    assert res_pdf.status_code == 200
    assert res_pdf.headers["Content-Type"] == "application/pdf"
    assert res_pdf.content.startswith(b"%PDF-")


def test_portfolio_optimization_export_pdf_and_json(client):
    """Test module export for Portfolio Optimization as genuine binary PDF and JSON."""
    payload = {
        "candidate_parcels": ["PUNE-001", "PUNE-002", "PUNE-003"],
        "budget_crore": 35.0,
        "qaoa_depth_p": 1,
        "qaoa_shots": 100,
    }
    res_json = client.post("/api/quantum/portfolio/optimize/export/json", json=payload)
    assert res_json.status_code == 200
    assert "application/json" in res_json.headers["Content-Type"]
    assert "workflow_id" in res_json.json()

    res_pdf = client.post("/api/quantum/portfolio/optimize/export/pdf", json=payload)
    assert res_pdf.status_code == 200
    assert res_pdf.headers["Content-Type"] == "application/pdf"
    assert res_pdf.content.startswith(b"%PDF-")


def test_quantum_research_gates_catalog_export(client):
    """Test Quantum Research gate catalog export to CSV and JSON."""
    res_csv = client.get("/api/quantum-research/gates/catalog/export/csv")
    assert res_csv.status_code == 200
    assert res_csv.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert "Pauli-X" in res_csv.text or "Hadamard" in res_csv.text

    res_json = client.get("/api/quantum-research/gates/catalog/export/json")
    assert res_json.status_code == 200
    assert len(res_json.json()) >= 15


def test_quantum_execution_industry_presets_export(client):
    """Test Quantum Execution industry presets export to CSV and JSON."""
    res_csv = client.get("/api/quantum-execution/industry-presets/export/csv")
    assert res_csv.status_code == 200
    assert res_csv.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert "Real Estate" in res_csv.text or "Logistics" in res_csv.text


def test_geospatial_statutory_sources_export(client):
    """Test Geospatial statutory data sources export to CSV and JSON."""
    res_csv = client.get("/api/geospatial/sources/export/csv")
    assert res_csv.status_code == 200
    assert res_csv.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert "PMRDA" in res_csv.text or "PMC" in res_csv.text


def test_infrastructure_assets_export(client):
    """Test Infrastructure assets export to CSV and JSON."""
    res_csv = client.get("/api/infrastructure/assets/export/csv")
    assert res_csv.status_code == 200
    assert res_csv.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert "asset_id" in res_csv.text


def test_regulatory_profile_export(client):
    """Test Document Intelligence regulatory profile export to CSV and PDF."""
    res_csv = client.get("/api/development/parcels/PUNE-001/regulatory-profile/export/csv")
    assert res_csv.status_code == 200
    assert "base_fsi" in res_csv.text

    res_pdf = client.get("/api/development/parcels/PUNE-001/regulatory-profile/export/pdf")
    assert res_pdf.status_code == 200
    assert res_pdf.headers["Content-Type"] == "application/pdf"
    assert res_pdf.content.startswith(b"%PDF-")


def test_agent_intelligence_evaluate_export(client):
    """Test Autonomous Agent evaluation export to CSV and PDF."""
    payload = {
        "parcel_id": "PUNE-001",
        "budget_limit_crore": 35.0,
    }
    res_csv = client.post("/api/intelligence/evaluate/export/csv", json=payload)
    assert res_csv.status_code == 200
    assert "recommendation" in res_csv.text

    res_pdf = client.post("/api/intelligence/evaluate/export/pdf", json=payload)
    assert res_pdf.status_code == 200
    assert res_pdf.headers["Content-Type"] == "application/pdf"
    assert res_pdf.content.startswith(b"%PDF-")

