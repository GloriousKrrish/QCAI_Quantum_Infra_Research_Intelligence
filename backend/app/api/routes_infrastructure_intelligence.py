"""
Phase 06 — Infrastructure Intelligence REST API Router.
Mounted under /api/infrastructure/*.
Exposes multi-modal transportation analysis, industrial logistics, utility proximity,
environmental overlays, network resilience, site comparisons, quantum-classical
facility location optimization, and report generation.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, Field

from backend.app.engines.infrastructure_intelligence import (
    DevelopmentUseCase,
    FacilityLocationOptimizationRequest,
    FacilityLocationOptimizationResponse,
    InfrastructureAssetRecord,
    InfrastructureCategory,
    InfrastructureHealthResponse,
    InfrastructureReportRequest,
    InfrastructureReportResponse,
    InfrastructureSiteEvaluation,
    SiteComparisonRequest,
    SiteComparisonResponse,
    SiteEvaluationRequest,
    get_infrastructure_graph,
    get_infrastructure_orchestrator,
    get_infrastructure_registry,
)
from backend.app.engines.infrastructure_intelligence.accessibility_engine import (
    AccessibilityIntelligenceEngine,
)
from backend.app.engines.infrastructure_intelligence.environmental_engine import (
    EnvironmentalIntelligenceEngine,
)
from backend.app.engines.infrastructure_intelligence.infrastructure_optimizer import (
    InfrastructureFacilityOptimizer,
)
from backend.app.engines.infrastructure_intelligence.infrastructure_scenarios import (
    InfrastructureScenarioEngine,
)
from backend.app.engines.infrastructure_intelligence.logistics_engine import (
    LogisticsIntelligenceEngine,
)
from backend.app.engines.infrastructure_intelligence.network_resilience import (
    NetworkResilienceEngine,
)
from backend.app.engines.infrastructure_intelligence.report_generator import (
    InfrastructureReportGenerator,
)
from backend.app.engines.infrastructure_intelligence.suitability_engine import (
    InfrastructureSuitabilityEngine,
)
from backend.app.engines.infrastructure_intelligence.transportation_engine import (
    TransportationIntelligenceEngine,
)
from backend.app.engines.infrastructure_intelligence.utilities_engine import (
    UtilitiesIntelligenceEngine,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/infrastructure",
    tags=["Phase 06 — Advanced Infrastructure Intelligence"],
)


# ═══════════════════════════════════════════════════════════════════════
# 1. SYSTEM HEALTH & ASSET CATALOG
# ═══════════════════════════════════════════════════════════════════════

@router.get("/health", response_model=InfrastructureHealthResponse)
def get_health() -> InfrastructureHealthResponse:
    """Check health status of Infrastructure Intelligence Engine and underlying spatial indices."""
    registry = get_infrastructure_registry()
    graph = get_infrastructure_graph()

    return InfrastructureHealthResponse(
        status="HEALTHY",
        version="06.0.0",
        registered_assets_count=registry.total_count,
        graph_nodes_count=graph.node_count,
        graph_edges_count=graph.edge_count,
        spatial_index_status="ACTIVE_KDTREE_UTM43N",
        database_status="ACTIVE_SQLITE_WAL",
        supported_use_cases=[u.value for u in DevelopmentUseCase],
    )


@router.get("/assets", response_model=List[InfrastructureAssetRecord])
def list_assets(
    category: Optional[InfrastructureCategory] = Query(None, description="Filter by category"),
    asset_type: Optional[str] = Query(None, description="Filter by asset type"),
) -> List[InfrastructureAssetRecord]:
    """Retrieve catalog of verified regional infrastructure assets."""
    registry = get_infrastructure_registry()
    return registry.list_assets(category=category, asset_type=asset_type)  # type: ignore


@router.get("/assets/{asset_id}", response_model=InfrastructureAssetRecord)
def get_asset_by_id(
    asset_id: str = Path(..., description="Unique infrastructure asset identifier")
) -> InfrastructureAssetRecord:
    """Retrieve single infrastructure asset record by ID."""
    registry = get_infrastructure_registry()
    asset = registry.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail=f"Infrastructure asset '{asset_id}' not found.")
    return asset


# ═══════════════════════════════════════════════════════════════════════
# 2. SITE EVALUATION & SPECIALIZED ANALYTICS
# ═══════════════════════════════════════════════════════════════════════

@router.post("/analyze/site", response_model=InfrastructureSiteEvaluation)
def evaluate_site_infrastructure(request: SiteEvaluationRequest) -> InfrastructureSiteEvaluation:
    """
    Run end-to-end multi-modal infrastructure intelligence evaluation for a coordinate.
    Persists evaluation record to SQLite WAL storage.
    """
    orchestrator = get_infrastructure_orchestrator()
    try:
        return orchestrator.evaluate_site(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Failed to evaluate site infrastructure")
        raise HTTPException(status_code=500, detail=f"Site infrastructure evaluation failed: {e}")


class CoordinateRequest(BaseModel):
    lat: float = Field(ge=-90.0, le=90.0)
    lng: float = Field(ge=-180.0, le=180.0)


@router.post("/analyze/accessibility")
def analyze_accessibility(request: CoordinateRequest) -> Dict[str, Any]:
    """Calculate multi-source network travel times and reachability envelopes."""
    engine = AccessibilityIntelligenceEngine()
    return engine.evaluate_accessibility_profile(request.lat, request.lng)


@router.post("/analyze/transport")
def analyze_transport(request: CoordinateRequest) -> Dict[str, Any]:
    """Analyze road connectivity, highway/metro proximity, and circuity."""
    engine = TransportationIntelligenceEngine()
    res = engine.analyze_transportation(request.lat, request.lng)
    return res.model_dump()


@router.post("/analyze/logistics")
def analyze_logistics(request: CoordinateRequest) -> Dict[str, Any]:
    """Analyze industrial cluster adjacency and logistics suitability."""
    engine = LogisticsIntelligenceEngine()
    res = engine.analyze_logistics(request.lat, request.lng)
    return res.model_dump()


@router.post("/analyze/utilities")
def analyze_utilities(request: CoordinateRequest) -> Dict[str, Any]:
    """Analyze utility network proximity and disclaim unverified capacity."""
    engine = UtilitiesIntelligenceEngine()
    res = engine.analyze_utilities(request.lat, request.lng)
    return res.model_dump()


@router.post("/analyze/environment")
def analyze_environment(request: CoordinateRequest) -> Dict[str, Any]:
    """Analyze hydrological proximity, floodline buffers, and terrain slope."""
    engine = EnvironmentalIntelligenceEngine()
    res = engine.analyze_environmental(request.lat, request.lng)
    return res.model_dump()


class NetworkRouteRequest(BaseModel):
    origin_node: str
    destination_node: str
    weight_key: str = "time_peak_min"


@router.post("/analyze/network")
def analyze_network_route(request: NetworkRouteRequest) -> Dict[str, Any]:
    """Calculate topological Dijkstra shortest path between two network nodes."""
    graph = get_infrastructure_graph()
    try:
        return graph.shortest_path_dijkstra(
            request.origin_node, request.destination_node, weight_key=request.weight_key
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze/resilience")
def analyze_resilience(request: CoordinateRequest) -> Dict[str, Any]:
    """Evaluate network redundancy and single points of failure."""
    engine = NetworkResilienceEngine()
    res = engine.evaluate_resilience(request.lat, request.lng)
    return res.model_dump()


# ═══════════════════════════════════════════════════════════════════════
# 3. SITE COMPARISONS & FACILITY OPTIMIZATION
# ═══════════════════════════════════════════════════════════════════════

@router.post("/compare/sites", response_model=SiteComparisonResponse)
def compare_sites(request: SiteComparisonRequest) -> SiteComparisonResponse:
    """Compare 2 to 10 candidate development sites across all infrastructure criteria."""
    orchestrator = get_infrastructure_orchestrator()
    scenario_engine = InfrastructureScenarioEngine()

    evaluated_sites = []
    for site_req in request.sites:
        site_req.target_use_case = request.target_use_case
        evaluated_sites.append(orchestrator.evaluate_site(site_req))

    return scenario_engine.compare_candidate_sites(evaluated_sites, request.target_use_case)


@router.post("/optimize/facility-location", response_model=FacilityLocationOptimizationResponse)
def optimize_facility_location(
    request: FacilityLocationOptimizationRequest,
) -> FacilityLocationOptimizationResponse:
    """
    Solve P-Median spatial facility location using exact HiGHS MILP and optional QAOA simulation.
    """
    optimizer = InfrastructureFacilityOptimizer()
    try:
        return optimizer.optimize_facility_locations(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Facility location optimization failed")
        raise HTTPException(status_code=500, detail=f"Optimization failed: {e}")


# ═══════════════════════════════════════════════════════════════════════
# 4. EXECUTION TRACES & REPORT GENERATION
# ═══════════════════════════════════════════════════════════════════════

@router.get("/executions/{execution_id}", response_model=InfrastructureSiteEvaluation)
def get_execution_trace(
    execution_id: str = Path(..., description="Unique evaluation execution ID")
) -> InfrastructureSiteEvaluation:
    """Retrieve persisted historical evaluation from SQLite database."""
    orchestrator = get_infrastructure_orchestrator()
    evaluation = orchestrator.get_evaluation(execution_id)
    if not evaluation:
        raise HTTPException(status_code=404, detail=f"Execution trace '{execution_id}' not found.")
    return evaluation


@router.post("/report/generate", response_model=InfrastructureReportResponse)
def generate_infrastructure_report(request: InfrastructureReportRequest) -> InfrastructureReportResponse:
    """Generate publication-grade Markdown dossier for an infrastructure evaluation."""
    generator = InfrastructureReportGenerator()
    orchestrator = get_infrastructure_orchestrator()

    if request.site_evaluation:
        evaluation = request.site_evaluation
    elif request.evaluation_id:
        evaluation = orchestrator.get_evaluation(request.evaluation_id)
        if not evaluation:
            raise HTTPException(status_code=404, detail=f"Evaluation ID '{request.evaluation_id}' not found.")
    else:
        raise HTTPException(status_code=400, detail="Must provide either site_evaluation or evaluation_id.")

    return generator.generate_report(
        evaluation,
        include_methodology=request.include_methodology,
        include_due_diligence_checklist=request.include_due_diligence_checklist,
    )


# ═══════════════════════════════════════════════════════════════════════
# 5. INFRASTRUCTURE EXPORT ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════

@router.get("/assets/export/csv", summary="Export Infrastructure Assets to CSV")
def export_infrastructure_assets_csv(
    category: Optional[InfrastructureCategory] = Query(None, description="Filter by category"),
):
    from backend.app.services.export_service import create_csv_response
    registry = get_infrastructure_registry()
    assets = registry.list_assets()
    if category:
        assets = [a for a in assets if a.category == category]

    rows = []
    for a in assets:
        rows.append({
            "asset_id": a.asset_id,
            "name": a.name,
            "category": a.category.value if hasattr(a.category, "value") else str(a.category),
            "asset_type": a.asset_type.value if hasattr(a.asset_type, "value") else str(a.asset_type),
            "jurisdiction": getattr(a, "jurisdiction", "PMRDA"),
            "lat": a.lat,
            "lon": a.lng,
        })
    return create_csv_response(rows=rows, filename="infrastructure_assets_registry.csv")


@router.get("/assets/export/json", summary="Export Infrastructure Assets to JSON")
def export_infrastructure_assets_json(
    category: Optional[InfrastructureCategory] = Query(None, description="Filter by category"),
):
    from backend.app.services.export_service import create_json_response
    registry = get_infrastructure_registry()
    assets = registry.list_assets()
    if category:
        assets = [a for a in assets if a.category == category]
    return create_json_response(data=[a.model_dump() for a in assets], filename="infrastructure_assets_registry.json")


@router.post("/evaluate/export/report", summary="Export Infrastructure Evaluation to Printable HTML")
def export_infrastructure_evaluation_report(request: SiteEvaluationRequest):
    from backend.app.services.export_service import create_html_report_response
    orchestrator = get_infrastructure_orchestrator()
    eval_res = orchestrator.evaluate_site(request)

    table_rows = [
        ["Overall Suitability Score", f"{eval_res.overall_suitability_score:.1f} / 100"],
        ["Suitability Category", eval_res.suitability_category.value if hasattr(eval_res.suitability_category, "value") else str(eval_res.suitability_category)],
        ["Transportation Score", f"{eval_res.transportation_score:.1f}"],
        ["Logistics Score", f"{eval_res.logistics_score:.1f}"],
        ["Utilities Score", f"{eval_res.utilities_score:.1f}"],
        ["Environmental Risk", f"{eval_res.environmental_risk_score:.1f}"],
        ["Network Resilience", f"{eval_res.network_resilience_score:.1f}"],
    ]

    tables = [{
        "title": "Infrastructure Multi-Modal Scoring Breakdown",
        "headers": ["Infrastructure Dimension", "Score / Assessment"],
        "rows": table_rows,
    }]

    metadata = {
        "site_id": eval_res.site_id,
        "site_name": eval_res.site_name,
        "use_case": eval_res.use_case.value if hasattr(eval_res.use_case, "value") else str(eval_res.use_case),
        "evaluated_at": eval_res.evaluation_timestamp,
    }

    notes = f"Infrastructure analysis performed for site '{eval_res.site_name}' against Pune urban transport networks and statutory utilities."

    return create_html_report_response(
        title=f"Infrastructure Intelligence Dossier — {eval_res.site_name}",
        subtitle=f"Site ID: {eval_res.site_id}",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"infrastructure_eval_{eval_res.site_id}.html",
    )


@router.post("/evaluate/export/pdf", summary="Export Infrastructure Evaluation to Genuine Binary PDF")
def export_infrastructure_evaluation_pdf(request: SiteEvaluationRequest):
    from backend.app.services.export_service import create_pdf_response
    orchestrator = get_infrastructure_orchestrator()
    eval_res = orchestrator.evaluate_site(request)

    table_rows = [
        ["Overall Suitability Score", f"{eval_res.overall_suitability_score:.1f} / 100"],
        ["Suitability Category", eval_res.suitability_category.value if hasattr(eval_res.suitability_category, "value") else str(eval_res.suitability_category)],
        ["Transportation Score", f"{eval_res.transportation_score:.1f}"],
        ["Logistics Score", f"{eval_res.logistics_score:.1f}"],
        ["Utilities Score", f"{eval_res.utilities_score:.1f}"],
        ["Environmental Risk", f"{eval_res.environmental_risk_score:.1f}"],
        ["Network Resilience", f"{eval_res.network_resilience_score:.1f}"],
    ]

    tables = [{
        "title": "Infrastructure Multi-Modal Scoring Breakdown",
        "headers": ["Infrastructure Dimension", "Score / Assessment"],
        "rows": table_rows,
    }]

    metadata = {
        "site_id": eval_res.site_id,
        "site_name": eval_res.site_name,
        "use_case": eval_res.use_case.value if hasattr(eval_res.use_case, "value") else str(eval_res.use_case),
        "evaluated_at": eval_res.evaluation_timestamp,
    }

    notes = f"Infrastructure analysis performed for site '{eval_res.site_name}' against Pune urban transport networks and statutory utilities."

    return create_pdf_response(
        title=f"Infrastructure Intelligence Dossier — {eval_res.site_name}",
        subtitle=f"Site ID: {eval_res.site_id}",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"infrastructure_eval_{eval_res.site_id}.pdf",
    )


@router.get(
    "/area-programmes",
    summary="List area-level public infrastructure programmes (Chakan ₹1,400 Cr, Hinjawadi ₹426.54 Cr)",
    description="Returns separate area-level government/MIDC/PMRDA public infrastructure programmes. Excluded from individual parcel CAPEX to prevent double counting.",
)
def list_area_infrastructure_programmes() -> List[Dict[str, Any]]:
    """Return all area-level public infrastructure programmes."""
    from backend.app.data.sources.area_infrastructure_programmes import get_all_area_infrastructure_programmes
    return get_all_area_infrastructure_programmes()


@router.get(
    "/area-programmes/{parcel_id}",
    summary="Get area-level public infrastructure programmes relevant to a parcel",
)
def get_parcel_area_programmes(parcel_id: str) -> List[Dict[str, Any]]:
    """Return area-level public infrastructure programmes for a parcel micro-market."""
    from backend.app.data.sources.area_infrastructure_programmes import get_area_programmes_for_parcel
    from backend.app.engines.real_estate.land_intelligence import get_parcel_by_id
    parcel = get_parcel_by_id(parcel_id)
    return get_area_programmes_for_parcel(parcel_id, parcel.name if parcel else None)

