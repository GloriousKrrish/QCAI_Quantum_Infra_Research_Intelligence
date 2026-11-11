"""
schemas.py - Typed Pydantic Request & Response Contracts for Unified Intelligence.

Phase 05.8 Intelligence Integration Layer:
Serialization contracts linking geospatial data, financial modeling, QML predictions,
quantum optimization solutions, and transparent human-in-the-loop decision reports.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# ── Health Schema ────────────────────────────────────────────────────────────

class IntelligenceHealthResponse(BaseModel):
    status: str = "OPERATIONAL"
    version: str = "1.0.0"
    connected_subsystems: List[str]
    qml_models_registered: List[str]
    optimization_solvers_available: List[str]
    supported_scenario_templates: List[str]
    disclaimer: str


# ── Normalized Parcel Schema ─────────────────────────────────────────────────

class NormalizedParcelData(BaseModel):
    parcel_id: str
    name: str
    latitude: float
    longitude: float
    utm_easting: float
    utm_northing: float
    area_acres: float
    price_crore: float
    price_per_acre_crore: float
    zone_type: str
    data_completeness_pct: float
    source_tier: str
    is_synthetic_fixture: bool
    raw_metadata: Dict[str, Any] = Field(default_factory=dict)


# ── Feature Vector Schema ───────────────────────────────────────────────────

class FeatureMetadataItem(BaseModel):
    name: str
    value: Optional[float]
    unit: str
    is_available: bool
    source_tier: str
    description: str


class ParcelFeatureVector(BaseModel):
    parcel_id: str
    features: List[FeatureMetadataItem]
    numerical_vector: List[float]
    data_completeness_pct: float
    provenance_hash: str


# ── Suitability Schemas ─────────────────────────────────────────────────────

class SuitabilityFactorScore(BaseModel):
    factor_name: str
    weight: float
    distance_km: Optional[float]
    score_0_to_100: float
    is_available: bool
    source_tier: str


class SuitabilityEvaluationResponse(BaseModel):
    parcel_id: str
    composite_suitability_score: float
    grade: str  # e.g., "A+", "A", "B", "C"
    factors: List[SuitabilityFactorScore]
    environmental_penalty_applied: float
    defence_restriction_penalty_applied: float
    data_completeness_pct: float
    confidence_score: float
    scientific_summary: str


# ── Risk Evaluation Schemas ──────────────────────────────────────────────────

class RiskFactorItem(BaseModel):
    dimension: str
    risk_score_0_to_100: float
    weight: float
    severity: str  # "LOW", "MODERATE", "ELEVATED", "HIGH"
    details: str
    mitigation_recommendation: str


class RiskEvaluationResponse(BaseModel):
    parcel_id: str
    composite_risk_score: float
    overall_risk_level: str
    dimensions: List[RiskFactorItem]
    flood_hazard_detected: bool
    hill_slope_hazard_detected: bool
    defence_buffer_violation: bool
    regulatory_friction_index: float
    scientific_summary: str


# ── Financial Feasibility Schemas ────────────────────────────────────────────

class FinancialScenarioRecord(BaseModel):
    scenario_name: str
    acquisition_cost_cr: float
    construction_cost_cr: float
    total_project_cost_cr: float
    projected_revenue_cr: float
    estimated_net_profit_cr: float
    roi_pct: float
    break_even_years: float
    is_viable: bool
    assumptions_summary: str


class FinancialScenarioResponse(BaseModel):
    parcel_id: str
    scenarios: List[FinancialScenarioRecord]
    baseline_roi_pct: float
    sensitivity_analysis: Dict[str, Any]
    disclaimer: str


class ScenarioComparisonRequest(BaseModel):
    parcel_ids: List[str]
    scenarios: List[str] = Field(default_factory=lambda: ["conservative", "balanced", "aggressive"])
    budget_cr: float = 40.0


class ScenarioComparisonResponse(BaseModel):
    comparison_table: List[Dict[str, Any]]
    pareto_efficient_parcels: List[str]
    tradeoff_summary: str


# ── Quantum ML Prediction Schemas ───────────────────────────────────────────

class QMLPredictionResult(BaseModel):
    model_type: str  # "vqc", "qnn", "qsvm", "hybrid_qml"
    task: str        # "suitability", "risk", "opportunity"
    predicted_class: int
    predicted_label: str
    prediction_probability: float
    classical_baseline_prediction: str
    classical_baseline_probability: float
    model_agreement: bool
    model_version: str
    simulation_backend: str
    uncertainty_limitation: str


# ── Portfolio Optimization Schemas ───────────────────────────────────────────

class PortfolioCandidateItem(BaseModel):
    id: str
    name: str
    cost_cr: float
    expected_roi_pct: float
    risk_score: float
    suitability_score: float
    micro_market: str
    latitude: float
    longitude: float


class PortfolioOptimizationRequest(BaseModel):
    candidate_parcels: Optional[List[PortfolioCandidateItem]] = None
    candidate_parcel_ids: Optional[List[str]] = None
    budget_cr: float = 40.0
    run_qaoa: bool = False
    qaoa_depth: int = Field(default=1, ge=1, le=5)
    shots: int = Field(default=1024, ge=128, le=4096)
    seed: int = 42


class SolverSolutionDetail(BaseModel):
    solver_name: str
    is_quantum: bool = False
    selected_parcel_ids: List[str]
    selected_parcel_names: List[str]
    total_spent_cr: float
    budget_cr: float
    is_feasible: bool
    budget_violation_cr: float
    unpenalized_roi_objective: float
    raw_qubo_energy: float
    optimality_gap: float
    approximation_ratio: float
    solve_time_ms: float
    solution_bitstring: str
    hardware_disclaimer: str


class PortfolioOptimizationResponse(BaseModel):
    execution_id: str
    problem_type: str = "Real Estate Parcel Acquisition"
    budget_cr: float
    candidate_count: int
    classical_optimal: SolverSolutionDetail
    qaoa_solution: Optional[SolverSolutionDetail] = None
    comparative_summary: str
    solver_concurrence: bool


# ── Comprehensive Evaluation Request & Decision Report ───────────────────────

class ParcelEvaluationRequest(BaseModel):
    parcel_id: Optional[str] = None
    custom_parcel: Optional[Dict[str, Any]] = None
    budget_cr: float = 40.0
    target_fsi: Optional[float] = None
    run_qml: bool = True
    qml_model: str = "vqc"


class BatchParcelEvaluationRequest(BaseModel):
    parcel_ids: List[str]
    budget_cr: float = 40.0
    run_qml: bool = True


class DecisionExplanationFactor(BaseModel):
    factor: str
    impact: str  # "POSITIVE", "NEGATIVE", "NEUTRAL"
    weight_importance: str  # "CRITICAL", "HIGH", "MODERATE"
    measured_evidence: str


class DecisionReportResponse(BaseModel):
    report_id: str
    execution_id: str
    timestamp: str
    parcel_id: str
    parcel_name: str
    location_coordinates: Dict[str, float]
    recommendation: str  # "STRONG_ACQUISITION", "QUALIFIED_ACQUISITION", etc.
    recommendation_rationale: str
    suitability: SuitabilityEvaluationResponse
    risk: RiskEvaluationResponse
    financial: FinancialScenarioResponse
    qml_assessment: Optional[QMLPredictionResult] = None
    decision_drivers: List[DecisionExplanationFactor]
    missing_data_warnings: List[str]
    human_review_required: bool
    human_review_checklist: List[str]
    reproducibility_hash: str
    disclaimer: str


# ── Execution Trace Ledger ───────────────────────────────────────────────────

class ExecutionTraceRecord(BaseModel):
    execution_id: str
    timestamp: float
    created_at_iso: str
    task_type: str
    target_ids: List[str]
    status: str  # "SUCCESS", "FAILED", "WARNING"
    duration_ms: float
    summary: str
    errors: List[str] = Field(default_factory=list)
    reproducibility_hash: str
