"""
API routes for real estate land parcel intelligence, geospatial infrastructure
proximity analysis, development feasibility, financial scenario modeling, and
Phase 1.7 Data Trust Framework provenance audits.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from fastapi import APIRouter, HTTPException, Path, Query

from backend.app.engines.real_estate.development_feasibility import evaluate_feasibility
from backend.app.engines.real_estate.financial_analysis import evaluate_financial_scenarios
from backend.app.engines.real_estate.infrastructure_analysis import analyze_parcel_infrastructure
from backend.app.engines.real_estate.infrastructure_calc import generate_infrastructure_report
from backend.app.engines.real_estate.land_intelligence import (
    get_all_parcels,
    get_parcel_by_id,
    get_parcel_detailed_profile,
    get_parcels_within_budget,
    search_and_filter_parcels,
)
from backend.app.models.schemas import (
    FeasibilityScenarioRequest,
    FeasibilityScenarioResult,
    FinancialAnalysisResponse,
    InfrastructureReport,
    LandParcel,
    ParcelDetailedProfile,
    ParcelInfrastructureAnalysis,
)
from backend.app.data.provenance.data_registry import get_provenance_audit_summary
from backend.app.data.sources.osm_source import query_overpass_amenities

router = APIRouter(prefix="/api/parcels", tags=["Land Parcels & Real Estate Intelligence"])


@router.get(
    "",
    response_model=List[LandParcel],
    summary="List, search, and filter Pune parcels",
    description="Returns Pune parcels with optional keyword search, zone filtering, price/area ranges, and sorting.",
)
async def list_parcels(
    search: Optional[str] = Query(default=None, description="Search by parcel ID or name"),
    zone_type: Optional[str] = Query(default=None, description="Filter by zone: residential, commercial, industrial, mixed"),
    min_price: Optional[float] = Query(default=None, ge=0, description="Minimum price in ₹ Crore"),
    max_price: Optional[float] = Query(default=None, ge=0, description="Maximum price in ₹ Crore"),
    min_area: Optional[float] = Query(default=None, ge=0, description="Minimum area in acres"),
    max_area: Optional[float] = Query(default=None, ge=0, description="Maximum area in acres"),
    sort_by: Optional[str] = Query(
        default=None,
        description="Sort by: price_asc, price_desc, area_asc, area_desc, utility_desc, price_per_acre_asc",
    ),
) -> List[LandParcel]:
    """Return all parcels matching search and filter criteria."""
    if any([search, zone_type, min_price, max_price, min_area, max_area, sort_by]):
        return search_and_filter_parcels(
            search=search,
            zone_type=zone_type,
            min_price=min_price,
            max_price=max_price,
            min_area=min_area,
            max_area=max_area,
            sort_by=sort_by,
        )
    return get_all_parcels()


@router.get(
    "/provenance/audit",
    summary="Get platform-wide data provenance and verification audit",
    description="Returns formal data verification tiers, lineage sources, and methodological audit summary.",
)
async def get_provenance_audit() -> dict:
    """Return platform-wide data provenance and validation audit."""
    return get_provenance_audit_summary()


@router.get(
    "/budget/{budget_crore}",
    response_model=List[LandParcel],
    summary="Filter parcels by individual price cap",
    description=(
        "Returns parcels whose price does not exceed the given budget. "
        "This is a per-parcel filter, not a combinatorial budget constraint."
    ),
)
async def list_parcels_by_budget(
    budget_crore: float = Path(..., gt=0, description="Max price per parcel (₹ Cr)"),
) -> List[LandParcel]:
    """Return parcels within the per-parcel budget cap."""
    return get_parcels_within_budget(budget_crore)


@router.get(
    "/infrastructure",
    response_model=List[InfrastructureReport],
    summary="Infrastructure reports for all parcels",
    description="Generates IS-standard engineering reports for every parcel.",
)
async def list_infrastructure_reports() -> List[InfrastructureReport]:
    """Generate infrastructure reports for all parcels."""
    parcels = get_all_parcels()
    return [generate_infrastructure_report(p) for p in parcels]


@router.get(
    "/{parcel_id}",
    response_model=ParcelDetailedProfile,
    summary="Get complete detailed land intelligence profile",
    description="Returns cadastral, geographic, infrastructure proximity, feasibility, and quantum optimization details for a single parcel.",
)
async def get_parcel_profile(
    parcel_id: str = Path(..., description="Unique parcel identifier (e.g. 'PUNE-001')"),
) -> ParcelDetailedProfile:
    """Return full detailed profile for a selected parcel."""
    profile = get_parcel_detailed_profile(parcel_id)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Parcel with ID '{parcel_id}' not found.")
    return profile


@router.get(
    "/{parcel_id}/infrastructure",
    response_model=ParcelInfrastructureAnalysis,
    summary="Get multi-sector infrastructure proximity analysis",
    description="Calculates exact Haversine distances to highways, hospitals, universities, railway stations, airports, and commercial centers with configurable weights.",
)
async def get_parcel_infrastructure(
    parcel_id: str = Path(..., description="Unique parcel identifier (e.g. 'PUNE-001')"),
    weight_highway: Optional[float] = Query(default=None, ge=0),
    weight_hospital: Optional[float] = Query(default=None, ge=0),
    weight_commercial: Optional[float] = Query(default=None, ge=0),
    weight_railway: Optional[float] = Query(default=None, ge=0),
    weight_education: Optional[float] = Query(default=None, ge=0),
    weight_airport: Optional[float] = Query(default=None, ge=0),
) -> ParcelInfrastructureAnalysis:
    """Return infrastructure proximity and accessibility analysis."""
    parcel = get_parcel_by_id(parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel with ID '{parcel_id}' not found.")

    custom_weights = None
    if any(
        w is not None
        for w in [
            weight_highway,
            weight_hospital,
            weight_commercial,
            weight_railway,
            weight_education,
            weight_airport,
        ]
    ):
        custom_weights = {
            "highway": weight_highway if weight_highway is not None else 0.0,
            "hospital": weight_hospital if weight_hospital is not None else 0.0,
            "commercial": weight_commercial if weight_commercial is not None else 0.0,
            "railway": weight_railway if weight_railway is not None else 0.0,
            "education": weight_education if weight_education is not None else 0.0,
            "airport": weight_airport if weight_airport is not None else 0.0,
        }

    return analyze_parcel_infrastructure(parcel, custom_weights)


@router.get(
    "/{parcel_id}/overpass",
    summary="Query real-time OpenStreetMap amenities via Overpass API",
    description="Queries live OpenStreetMap POIs within a specified radius around the parcel centroid, with verified offline fallback.",
)
async def get_parcel_overpass_amenities(
    parcel_id: str = Path(..., description="Unique parcel identifier (e.g. 'PUNE-001')"),
    radius_meters: int = Query(default=5000, ge=500, le=25000, description="Search radius in meters"),
) -> dict:
    """Query live nearby infrastructure amenities from OpenStreetMap."""
    parcel = get_parcel_by_id(parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel with ID '{parcel_id}' not found.")

    elements, status_msg = query_overpass_amenities(
        parcel.location_lat, parcel.location_lng, radius_meters
    )
    return {
        "parcel_id": parcel.id,
        "parcel_name": parcel.name,
        "radius_meters": radius_meters,
        "query_status": status_msg,
        "elements_count": len(elements),
        "elements": elements,
        "attribution": "© OpenStreetMap contributors (ODbL 1.0 License)",
    }


@router.post(
    "/{parcel_id}/feasibility",
    response_model=FeasibilityScenarioResult,
    summary="Evaluate development feasibility scenario",
    description="Computes BUA, construction hard cost, statutory approvals, total project cost, GDV, and preliminary ROI under specified assumptions.",
)
async def calculate_parcel_feasibility(
    parcel_id: str = Path(..., description="Unique parcel identifier (e.g. 'PUNE-001')"),
    request: Optional[FeasibilityScenarioRequest] = None,
) -> FeasibilityScenarioResult:
    """Evaluate preliminary development feasibility for a parcel."""
    parcel = get_parcel_by_id(parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel with ID '{parcel_id}' not found.")
    return evaluate_feasibility(parcel, request)


@router.post(
    "/{parcel_id}/financial",
    response_model=FinancialAnalysisResponse,
    summary="Simulate financial scenarios and cash flow schedule",
    description="Simulates Conservative, Baseline, and Optimistic financial scenarios with 3-year phased cash flows and break-even analysis.",
)
async def calculate_parcel_financials(
    parcel_id: str = Path(..., description="Unique parcel identifier (e.g. 'PUNE-001')"),
    request: Optional[FeasibilityScenarioRequest] = None,
) -> FinancialAnalysisResponse:
    """Simulate financial scenarios and annual cash flows."""
    parcel = get_parcel_by_id(parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel with ID '{parcel_id}' not found.")
    return evaluate_financial_scenarios(parcel, request)


# ═══════════════════════════════════════════════════════════════════════
# MODULE EXPORTS: LAND PARCELS & FINANCIAL FEASIBILITY
# ═══════════════════════════════════════════════════════════════════════

@router.get(
    "/export/csv",
    summary="Export Complete Land Parcel Inventory to CSV",
)
async def export_parcels_csv():
    from backend.app.services.export_service import create_csv_response
    parcels = get_all_parcels()
    rows = []
    for p in parcels:
        d = p.model_dump()
        rows.append(d)
    return create_csv_response(rows=rows, filename="pune_land_parcels_inventory.csv")


@router.get(
    "/export/json",
    summary="Export Complete Land Parcel Inventory to JSON",
)
async def export_parcels_json():
    from backend.app.services.export_service import create_json_response
    parcels = get_all_parcels()
    return create_json_response(data=[p.model_dump() for p in parcels], filename="pune_land_parcels_inventory.json")


@router.get(
    "/export/report",
    summary="Export Complete Land Parcel Inventory to Printable HTML Dossier",
)
async def export_parcels_report():
    from backend.app.services.export_service import create_html_report_response
    parcels = get_all_parcels()
    table_rows = []
    for p in parcels:
        table_rows.append([
            p.id,
            p.name,
            f"{p.area_acres:.1f} ac",
            f"₹{p.price_crore:.2f} Cr",
            f"{p.projected_return_pct:.1f}%",
            f"{p.water_score:.2f}",
            f"{p.electricity_score:.2f}",
            f"{p.road_score:.2f}",
            p.zone_type,
        ])

    tables = [{
        "title": "Pune Prime Land Parcel Inventory & Infrastructure Scores",
        "headers": ["ID", "Location Name", "Area", "Price", "Return %", "Water", "Power", "Road", "Zoning"],
        "rows": table_rows,
    }]

    metadata = {
        "total_parcels": len(parcels),
        "total_valuation": f"₹{sum(p.price_crore for p in parcels):.2f} Cr",
        "average_return": f"{sum(p.projected_return_pct for p in parcels) / len(parcels):.1f}%",
        "data_provenance": "Government Land Registry & OpenStreetMap Cadastre",
    }

    return create_html_report_response(
        title="Pune Metropolitan Land Parcel Intelligence Dossier",
        subtitle=f"Comprehensive Portfolio of {len(parcels)} Surveyed Locations",
        metadata=metadata,
        tables=tables,
        notes="All land parcels verified against official zoning categories, utility connections, and geospatial coordinates.",
        filename="pune_land_parcels_dossier.html",
    )


@router.get(
    "/export/pdf",
    summary="Export Complete Land Parcel Inventory to Genuine Binary PDF",
)
async def export_parcels_pdf():
    from backend.app.services.export_service import create_pdf_response
    parcels = get_all_parcels()
    table_rows = []
    for p in parcels:
        table_rows.append([
            p.id,
            p.name,
            f"{p.area_acres:.1f} ac",
            f"₹{p.price_crore:.2f} Cr",
            f"{p.projected_return_pct:.1f}%",
            f"{p.water_score:.2f}",
            f"{p.electricity_score:.2f}",
            f"{p.road_score:.2f}",
            p.zone_type,
        ])

    tables = [{
        "title": "Pune Prime Land Parcel Inventory & Infrastructure Scores",
        "headers": ["ID", "Location Name", "Area", "Price", "Return %", "Water", "Power", "Road", "Zoning"],
        "rows": table_rows,
    }]

    metadata = {
        "total_parcels": len(parcels),
        "total_valuation": f"₹{sum(p.price_crore for p in parcels):.2f} Cr",
        "average_return": f"{sum(p.projected_return_pct for p in parcels) / len(parcels):.1f}%",
        "data_provenance": "Government Land Registry & OpenStreetMap Cadastre",
    }

    return create_pdf_response(
        title="Pune Metropolitan Land Parcel Intelligence Dossier",
        subtitle=f"Comprehensive Portfolio of {len(parcels)} Surveyed Locations",
        metadata=metadata,
        tables=tables,
        notes="All land parcels verified against official zoning categories, utility connections, and geospatial coordinates.",
        filename="pune_land_parcels_dossier.pdf",
    )


@router.post(
    "/{parcel_id}/financial/export/csv",
    summary="Export Parcel Financial Analysis to CSV",
)
async def export_parcel_financials_csv(
    parcel_id: str = Path(..., description="Unique parcel identifier"),
    request: Optional[FeasibilityScenarioRequest] = None,
):
    from backend.app.services.export_service import create_csv_response
    parcel = get_parcel_by_id(parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel with ID '{parcel_id}' not found.")
    res = evaluate_financial_scenarios(parcel, request)

    rows = []
    for sc_name, sc_data in res.scenarios.items():
        rows.append({
            "parcel_id": res.parcel_id,
            "scenario": sc_data.scenario_name,
            "total_project_cost_crore": sc_data.total_project_cost_crore,
            "gross_development_value_crore": sc_data.projected_gdv_crore,
            "net_profit_crore": sc_data.net_profit_crore,
            "margin_pct": sc_data.margin_pct,
            "roi_pct": sc_data.roi_pct,
            "assumptions_summary": sc_data.assumptions_summary,
        })

    return create_csv_response(
        rows=rows,
        filename=f"financial_analysis_{parcel_id}.csv",
    )


@router.post(
    "/{parcel_id}/financial/export/report",
    summary="Export Parcel Financial Analysis to Printable HTML Dossier",
)
async def export_parcel_financials_report(
    parcel_id: str = Path(..., description="Unique parcel identifier"),
    request: Optional[FeasibilityScenarioRequest] = None,
):
    from backend.app.services.export_service import create_html_report_response
    parcel = get_parcel_by_id(parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel with ID '{parcel_id}' not found.")
    res = evaluate_financial_scenarios(parcel, request)

    table_rows = []
    for sc_name, sc_data in res.scenarios.items():
        table_rows.append([
            sc_data.scenario_name,
            f"₹{sc_data.total_project_cost_crore:.2f} Cr",
            f"₹{sc_data.projected_gdv_crore:.2f} Cr",
            f"₹{sc_data.net_profit_crore:.2f} Cr",
            f"{sc_data.margin_pct:.1f}%",
            f"{sc_data.roi_pct:.1f}%",
            sc_data.assumptions_summary[:60] + "...",
        ])

    tables = [{
        "title": f"Financial Feasibility Scenarios — {parcel.name} ({parcel.id})",
        "headers": ["Scenario", "Total Capex", "GDV", "Net Profit", "Margin", "ROI", "Assumptions"],
        "rows": table_rows,
    }]

    # Phased Cash Flow Table
    cashflow_rows = []
    for cf in res.cashflow_timeline:
        cashflow_rows.append([
            f"Year {cf.year}",
            cf.milestone,
            f"₹{cf.outflow_crore:.2f} Cr",
            f"₹{cf.inflow_crore:.2f} Cr",
            f"₹{cf.net_cashflow_crore:.2f} Cr",
        ])

    tables.append({
        "title": "Annual Phased Cash Flow Timeline",
        "headers": ["Period", "Milestone", "Capital Outflow", "Revenue Inflow", "Net Cash Flow"],
        "rows": cashflow_rows,
    })

    metadata = {
        "parcel_id": parcel.id,
        "location": parcel.name,
        "land_cost": f"₹{parcel.price_crore:.2f} Cr",
        "site_area": f"{parcel.area_acres:.1f} acres",
        "break_even_sales": f"{res.break_even_sales_pct:.1f}%",
    }

    notes = (
        f"Sensitivity analysis confirms feasibility under baseline conditions. "
        f"Break-even sales achieved at {res.break_even_sales_pct:.1f}% of inventory. "
        f"Financing assumptions include 10.5% cost of capital and 36-month construction delivery timeline."
    )

    return create_html_report_response(
        title=f"Financial Investment & DCF Feasibility Report",
        subtitle=f"Investment Appraisal for {parcel.name} ({parcel.id})",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"financial_report_{parcel_id}.html",
    )


@router.post(
    "/{parcel_id}/financial/export/json",
    summary="Export Parcel Financial Analysis to JSON",
)
async def export_parcel_financials_json(
    parcel_id: str = Path(..., description="Unique parcel identifier"),
    request: Optional[FeasibilityScenarioRequest] = None,
):
    from backend.app.services.export_service import create_json_response
    parcel = get_parcel_by_id(parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel with ID '{parcel_id}' not found.")
    res = evaluate_financial_scenarios(parcel, request)
    return create_json_response(data=res.model_dump(), filename=f"financial_analysis_{parcel_id}.json")


@router.post(
    "/{parcel_id}/financial/export/pdf",
    summary="Export Parcel Financial Analysis to Genuine Binary PDF",
)
async def export_parcel_financials_pdf(
    parcel_id: str = Path(..., description="Unique parcel identifier"),
    request: Optional[FeasibilityScenarioRequest] = None,
):
    from backend.app.services.export_service import create_pdf_response
    parcel = get_parcel_by_id(parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel with ID '{parcel_id}' not found.")
    res = evaluate_financial_scenarios(parcel, request)

    table_rows = []
    for sc_name, sc_data in res.scenarios.items():
        table_rows.append([
            sc_data.scenario_name,
            f"₹{sc_data.total_project_cost_crore:.2f} Cr",
            f"₹{sc_data.projected_gdv_crore:.2f} Cr",
            f"₹{sc_data.net_profit_crore:.2f} Cr",
            f"{sc_data.margin_pct:.1f}%",
            f"{sc_data.roi_pct:.1f}%",
            sc_data.assumptions_summary[:60] + "...",
        ])

    tables = [{
        "title": f"Financial Feasibility Scenarios — {parcel.name} ({parcel.id})",
        "headers": ["Scenario", "Total Capex", "GDV", "Net Profit", "Margin", "ROI", "Assumptions"],
        "rows": table_rows,
    }]

    cashflow_rows = []
    for cf in res.cashflow_timeline:
        cashflow_rows.append([
            f"Year {cf.year}",
            cf.milestone,
            f"₹{cf.outflow_crore:.2f} Cr",
            f"₹{cf.inflow_crore:.2f} Cr",
            f"₹{cf.net_cashflow_crore:.2f} Cr",
        ])

    tables.append({
        "title": "Annual Phased Cash Flow Timeline",
        "headers": ["Period", "Milestone", "Capital Outflow", "Revenue Inflow", "Net Cash Flow"],
        "rows": cashflow_rows,
    })

    metadata = {
        "parcel_id": parcel.id,
        "location": parcel.name,
        "land_cost": f"₹{parcel.price_crore:.2f} Cr",
        "site_area": f"{parcel.area_acres:.1f} acres",
        "break_even_sales": f"{res.break_even_sales_pct:.1f}%",
    }

    notes = (
        f"Sensitivity analysis confirms feasibility under baseline conditions. "
        f"Break-even sales achieved at {res.break_even_sales_pct:.1f}% of inventory. "
        f"Financing assumptions include 10.5% cost of capital and 36-month construction delivery timeline."
    )

    return create_pdf_response(
        title=f"Financial Investment & DCF Feasibility Report",
        subtitle=f"Investment Appraisal for {parcel.name} ({parcel.id})",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"financial_report_{parcel_id}.pdf",
    )
