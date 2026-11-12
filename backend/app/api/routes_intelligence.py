"""
routes_intelligence.py - FastAPI Router for Unified Quantum-Classical Real Estate Intelligence.

Phase 05.8 Master Intelligence Router:
Mounts at /api/intelligence/*, providing 14 typed endpoints spanning:
- End-to-end parcel evaluation & decision reporting
- Spatial suitability & 5-dimensional risk profiling
- Multi-scenario financial feasibility & sensitivity stress tests
- Portfolio optimization via classical exact (HiGHS) and user-triggered QAOA simulation
- Multi-scenario cross-parcel Pareto frontiers
- Audit traces and data provenance ledgers
"""

from __future__ import annotations
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, Query, status

from backend.app.engines.intelligence import (
    IntelligenceHealthResponse,
    NormalizedParcelData,
    ParcelFeatureVector,
    SuitabilityEvaluationResponse,
    RiskEvaluationResponse,
    FinancialScenarioResponse,
    ScenarioComparisonRequest,
    ScenarioComparisonResponse,
    PortfolioCandidateItem,
    PortfolioOptimizationRequest,
    PortfolioOptimizationResponse,
    ParcelEvaluationRequest,
    BatchParcelEvaluationRequest,
    DecisionReportResponse,
    ExecutionTraceRecord,
    IntelligenceDataNormalizer,
    IntelligenceFeatureBuilder,
    SuitabilityIntelligencePipeline,
    RiskIntelligencePipeline,
    FinancialIntelligencePipeline,
    QMLIntelligenceAdapter,
    OptimizationIntelligenceAdapter,
    ClassicalQuantumComparator,
    ScenarioIntelligenceEngine,
    DecisionIntelligenceEngine,
    IntelligenceProvenanceValidator,
    IntelligenceOrchestrator,
    DecisionReportGenerator,
    DEFAULT_CANDIDATE_PARCELS,
)

router = APIRouter(prefix="/api/intelligence", tags=["Unified Real Estate Intelligence"])


# ── 1. Health & Capabilities ──────────────────────────────────────────────────

@router.get("/health", response_model=IntelligenceHealthResponse)
async def get_intelligence_health() -> IntelligenceHealthResponse:
    """
    Returns integration health, connected subsystems, registered models, and hardware disclaimers.
    """
    return IntelligenceHealthResponse(
        status="OPERATIONAL",
        version="1.0.0",
        connected_subsystems=[
            "Real Estate Intelligence Studio (Phase 1.6)",
            "Geospatial Intelligence Engine (Phase 1.8)",
            "MapLibre Digital Twin (Phase 1.8.5)",
            "Data Provenance & Authenticity Guard (Phase 1.8.6)",
            "Advanced Quantum Optimization Engine (Phase 04)",
            "Quantum Machine Learning Framework (Phase 05.1-05.5)",
            "QML Scientific Research Engine (Phase 05.6)",
            "Quantum Optimization Research Engine (Phase 05.7)",
        ],
        qml_models_registered=["VQC (Ansatz 4Q)", "QNN (Estimator)", "QSVM (Projected Kernel)", "Hybrid QML MLP"],
        optimization_solvers_available=["HiGHS MILP", "Greedy", "Simulated Annealing", "Brute Force", "QAOA (Qiskit Aer)"],
        supported_scenario_templates=["conservative", "balanced", "aggressive", "infrastructure_led", "budget_constrained", "custom"],
        disclaimer="Simulated locally via Qiskit Aer 0.18.2 on classical CPU. No quantum hardware or quantum supremacy claimed.",
    )


# ── 2. End-to-End Parcel Evaluation ──────────────────────────────────────────

@router.post("/evaluate-parcel", response_model=DecisionReportResponse)
async def evaluate_parcel(request: ParcelEvaluationRequest) -> DecisionReportResponse:
    """
    Executes end-to-end evaluation: spatial suitability, risk profile, financial scenarios,
    QML assessment, and transparent investment recommendation with human review checklist.
    """
    try:
        report = IntelligenceOrchestrator.evaluate_parcel(request)
        return report
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Parcel evaluation failed: {str(e)}",
        )


@router.post("/evaluate-batch", response_model=List[DecisionReportResponse])
async def evaluate_batch(request: BatchParcelEvaluationRequest) -> List[DecisionReportResponse]:
    """
    Batch evaluates multiple parcels sequentially with execution ledger tracking.
    """
    try:
        return IntelligenceOrchestrator.evaluate_batch(request)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Batch evaluation failed: {str(e)}",
        )


# ── 3. Spatial Suitability Pipeline ──────────────────────────────────────────

@router.post("/suitability", response_model=SuitabilityEvaluationResponse)
async def evaluate_suitability(parcel: Dict[str, Any]) -> SuitabilityEvaluationResponse:
    """
    Computes multi-criteria spatial suitability scoring with road, transit, and civic infrastructure weights.
    """
    try:
        norm_p = IntelligenceDataNormalizer.normalize_parcel(parcel)
        return SuitabilityIntelligencePipeline.evaluate(norm_p)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Suitability scoring failed: {str(e)}",
        )


# ── 4. Multi-Dimensional Risk Pipeline ────────────────────────────────────────

@router.post("/risk", response_model=RiskEvaluationResponse)
async def evaluate_risk(parcel: Dict[str, Any]) -> RiskEvaluationResponse:
    """
    Evaluates 5 orthogonal risk dimensions: environmental hazards, zoning, infrastructure, financial, and data uncertainty.
    """
    try:
        norm_p = IntelligenceDataNormalizer.normalize_parcel(parcel)
        return RiskIntelligencePipeline.evaluate(norm_p)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Risk evaluation failed: {str(e)}",
        )


# ── 5. Financial Feasibility Pipeline ─────────────────────────────────────────

@router.post("/financial-scenario", response_model=FinancialScenarioResponse)
async def evaluate_financial_scenarios(
    parcel: Dict[str, Any],
    budget_cr: float = Query(default=40.0, description="Acquisition budget limit in Crore"),
) -> FinancialScenarioResponse:
    """
    Generates 5-tier financial scenarios (Conservative, Balanced, Aggressive, Infrastructure-Led, Budget-Constrained)
    and executes price-cost sensitivity stress tests.
    """
    try:
        norm_p = IntelligenceDataNormalizer.normalize_parcel(parcel)
        return FinancialIntelligencePipeline.evaluate(norm_p, budget_cr=budget_cr)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Financial scenario modeling failed: {str(e)}",
        )


# ── 6. Multi-Scenario Cross-Parcel Comparison ─────────────────────────────────

@router.post("/scenario/compare", response_model=ScenarioComparisonResponse)
async def compare_scenarios(request: ScenarioComparisonRequest) -> ScenarioComparisonResponse:
    """
    Compares investment scenarios across multiple parcels and extracts the Pareto-optimal investment frontier.
    """
    try:
        return ScenarioIntelligenceEngine.compare_scenarios(request)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cross-parcel scenario comparison failed: {str(e)}",
        )


# ── 7. Portfolio Optimization Endpoints ──────────────────────────────────────

@router.post("/portfolio/prepare", response_model=List[PortfolioCandidateItem])
async def prepare_portfolio_candidates() -> List[PortfolioCandidateItem]:
    """
    Returns candidate parcels available for portfolio acquisition optimization.
    """
    return OptimizationIntelligenceAdapter.get_default_candidates()


@router.post("/portfolio/solve-classical", response_model=PortfolioOptimizationResponse)
async def solve_portfolio_classical(request: PortfolioOptimizationRequest) -> PortfolioOptimizationResponse:
    """
    Solves parcel portfolio acquisition using exact classical HiGHS MILP solver.
    """
    try:
        req = request.model_copy(update={"run_qaoa": False})
        return OptimizationIntelligenceAdapter.solve_portfolio(req)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Classical portfolio solve failed: {str(e)}",
        )


@router.post("/portfolio/solve-qaoa", response_model=PortfolioOptimizationResponse)
async def solve_portfolio_qaoa(request: PortfolioOptimizationRequest) -> PortfolioOptimizationResponse:
    """
    Executes user-triggered QAOA quantum simulation on the portfolio QUBO alongside classical verification.
    """
    try:
        req = request.model_copy(update={"run_qaoa": True})
        return OptimizationIntelligenceAdapter.solve_portfolio(req)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"QAOA portfolio solve failed: {str(e)}",
        )


@router.post("/portfolio/compare")
async def compare_portfolio_solvers(request: PortfolioOptimizationRequest) -> Dict[str, Any]:
    """
    Generates side-by-side solver comparison matrix (HiGHS vs QAOA) with approximation ratio and overlap metrics.
    """
    try:
        req = request.model_copy(update={"run_qaoa": True})
        sol = OptimizationIntelligenceAdapter.solve_portfolio(req)
        return ClassicalQuantumComparator.compare_portfolio_solvers(sol)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Portfolio solver comparison failed: {str(e)}",
        )


# ── 8. Execution Traces & Reports Ledgers ────────────────────────────────────

@router.get("/executions/{execution_id}", response_model=ExecutionTraceRecord)
async def get_execution_trace(execution_id: str) -> ExecutionTraceRecord:
    """
    Retrieves execution trace record by ID.
    """
    trace = IntelligenceOrchestrator.get_execution_trace(execution_id)
    if not trace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Execution trace '{execution_id}' not found.",
        )
    return trace


@router.get("/reports/{report_id}", response_model=DecisionReportResponse)
async def get_decision_report(report_id: str) -> DecisionReportResponse:
    """
    Retrieves decision report by report ID.
    """
    report = IntelligenceOrchestrator.get_report(report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report '{report_id}' not found in active ledger.",
        )
    return report


@router.get("/reports/{report_id}/markdown")
async def get_report_markdown(report_id: str) -> Dict[str, str]:
    """
    Renders publication-grade Markdown text for the specified decision report.
    """
    report = IntelligenceOrchestrator.get_report(report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report '{report_id}' not found.",
        )
    md_content = DecisionReportGenerator.to_markdown(report)
    return {"report_id": report_id, "markdown": md_content}


@router.get("/provenance/{parcel_id}")
async def audit_parcel_provenance(parcel_id: str) -> Dict[str, Any]:
    """
    Audits parcel data provenance and anti-hallucination compliance.
    """
    parcels_map = {p["id"]: p for p in DEFAULT_CANDIDATE_PARCELS}
    raw = parcels_map.get(parcel_id, {
        "id": parcel_id,
        "name": f"Parcel {parcel_id}",
        "latitude": 18.55,
        "longitude": 73.80,
        "area_acres": 5.0,
        "price_crore": 20.0,
        "data_provenance": "ESTIMATED_VALUE",
    })
    norm_p = IntelligenceDataNormalizer.normalize_parcel(raw)
    return IntelligenceProvenanceValidator.audit_parcel_provenance(norm_p)


# ── Autonomous Agent Intelligence Export Endpoints ───────────────────────────

@router.post("/evaluate/export/csv", summary="Export Multi-Agent Parcel Evaluation to CSV")
async def export_agent_evaluation_csv(req: ParcelEvaluationRequest):
    from backend.app.services.export_service import create_csv_response
    rep = IntelligenceOrchestrator.evaluate_parcel(req)
    rows = [{
        "report_id": rep.report_id,
        "parcel_id": rep.parcel_id,
        "parcel_name": rep.parcel_name,
        "recommendation": rep.recommendation.value if hasattr(rep.recommendation, "value") else str(rep.recommendation),
        "suitability_score": rep.suitability.composite_suitability_score,
        "risk_level": rep.risk.overall_risk_level,
        "risk_score": rep.risk.composite_risk_score,
        "baseline_roi_pct": rep.financial.baseline_roi_pct,
        "timestamp": rep.timestamp,
    }]
    return create_csv_response(rows=rows, filename=f"agent_evaluation_{rep.parcel_id}.csv")


@router.post("/evaluate/export/json", summary="Export Multi-Agent Parcel Evaluation to JSON")
async def export_agent_evaluation_json(req: ParcelEvaluationRequest):
    from backend.app.services.export_service import create_json_response
    rep = IntelligenceOrchestrator.evaluate_parcel(req)
    return create_json_response(data=rep.model_dump(), filename=f"agent_evaluation_{rep.parcel_id}.json")


@router.post("/evaluate/export/report", summary="Export Multi-Agent Parcel Evaluation to Printable HTML")
async def export_agent_evaluation_report(req: ParcelEvaluationRequest):
    from backend.app.services.export_service import create_html_report_response
    rep = IntelligenceOrchestrator.evaluate_parcel(req)

    table_rows = [
        ["Autonomous Recommendation", rep.recommendation.value if hasattr(rep.recommendation, "value") else str(rep.recommendation)],
        ["Overall Suitability Index", f"{rep.suitability.composite_suitability_score:.1f} / 100 ({rep.suitability.grade})"],
        ["Composite Risk Score", f"{rep.risk.composite_risk_score:.2f} ({rep.risk.overall_risk_level})"],
        ["Baseline Projected ROI", f"{rep.financial.baseline_roi_pct:.1f}%"],
        ["Execution ID", rep.execution_id],
        ["Reproducibility SHA-256", rep.reproducibility_hash[:16] + "..."],
    ]

    tables = [{
        "title": "Autonomous Multi-Agent Consensus Assessment",
        "headers": ["Intelligence Dimension", "Agent Evaluation"],
        "rows": table_rows,
    }]

    metadata = {
        "report_id": rep.report_id,
        "parcel_id": rep.parcel_id,
        "parcel_name": rep.parcel_name,
        "timestamp": rep.timestamp,
    }

    notes = rep.recommendation_rationale

    return create_html_report_response(
        title=f"Autonomous Agent Intelligence Dossier — {rep.parcel_name}",
        subtitle=f"Multi-Agent Evaluation Report {rep.report_id}",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"agent_eval_{rep.parcel_id}.html",
    )


@router.post("/evaluate/export/pdf", summary="Export Multi-Agent Parcel Evaluation to Genuine Binary PDF")
async def export_agent_evaluation_pdf(req: ParcelEvaluationRequest):
    from backend.app.services.export_service import create_pdf_response
    rep = IntelligenceOrchestrator.evaluate_parcel(req)

    table_rows = [
        ["Autonomous Recommendation", rep.recommendation.value if hasattr(rep.recommendation, "value") else str(rep.recommendation)],
        ["Overall Suitability Index", f"{rep.suitability.composite_suitability_score:.1f} / 100 ({rep.suitability.grade})"],
        ["Composite Risk Score", f"{rep.risk.composite_risk_score:.2f} ({rep.risk.overall_risk_level})"],
        ["Baseline Projected ROI", f"{rep.financial.baseline_roi_pct:.1f}%"],
        ["Execution ID", rep.execution_id],
        ["Reproducibility SHA-256", rep.reproducibility_hash[:16] + "..."],
    ]

    tables = [{
        "title": "Autonomous Multi-Agent Consensus Assessment",
        "headers": ["Intelligence Dimension", "Agent Evaluation"],
        "rows": table_rows,
    }]

    metadata = {
        "report_id": rep.report_id,
        "parcel_id": rep.parcel_id,
        "parcel_name": rep.parcel_name,
        "timestamp": rep.timestamp,
    }

    notes = rep.recommendation_rationale

    return create_pdf_response(
        title=f"Autonomous Agent Intelligence Dossier — {rep.parcel_name}",
        subtitle=f"Multi-Agent Evaluation Report {rep.report_id}",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"agent_eval_{rep.parcel_id}.pdf",
    )

