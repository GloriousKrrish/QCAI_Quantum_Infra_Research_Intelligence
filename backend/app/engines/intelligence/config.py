"""
config.py - Configuration Contracts for Unified Quantum-Classical Real Estate Intelligence.

Phase 05.8 Intelligence Integration Layer:
Defines configuration schemas, evaluation thresholds, analytical weights,
and provenance tiers for unifying geospatial, financial, QML, and quantum optimization workflows.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any


class IntelligenceTaskType(str, Enum):
    SUITABILITY = "suitability"
    RISK_EVALUATION = "risk_evaluation"
    FINANCIAL_SCENARIO = "financial_scenario"
    PORTFOLIO_OPTIMIZATION = "portfolio_optimization"
    COMPREHENSIVE_DECISION = "comprehensive_decision"


class QMLModelType(str, Enum):
    VQC = "vqc"
    QNN = "qnn"
    QSVM = "qsvm"
    HYBRID_QML = "hybrid_qml"


class ScenarioTemplateType(str, Enum):
    CONSERVATIVE = "conservative"
    BALANCED = "balanced"
    AGGRESSIVE = "aggressive"
    INFRASTRUCTURE_LED = "infrastructure_led"
    BUDGET_CONSTRAINED = "budget_constrained"
    CUSTOM = "custom"


class DataSourceTier(str, Enum):
    STATUTORY_OPEN_DATA = "STATUTORY_OPEN_DATA"       # PMC, PMRDA, IGR Maharashtra, OSM geodetic nodes
    MODEL_PREDICTION = "MODEL_PREDICTION"             # QML, classical ML predictions
    ESTIMATED_VALUE = "ESTIMATED_VALUE"               # IRC speed transit models, Haversine distances
    USER_ASSUMPTION = "USER_ASSUMPTION"               # Custom financial & budget inputs
    SYNTHETIC_BENCHMARK = "SYNTHETIC_BENCHMARK"       # Controlled test fixtures & benchmarks


class DecisionRecommendationType(str, Enum):
    STRONG_ACQUISITION = "STRONG_ACQUISITION"
    QUALIFIED_ACQUISITION = "QUALIFIED_ACQUISITION"
    FURTHER_DUE_DILIGENCE = "FURTHER_DUE_DILIGENCE"
    DEFER_REJECT = "DEFER_REJECT"


class RiskLevel(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    ELEVATED = "ELEVATED"
    HIGH = "HIGH"


@dataclass
class SuitabilityWeightsConfig:
    """Weights for multi-criteria spatial suitability scoring (sum = 100.0)."""
    highway_access: float = 20.0
    metro_transit: float = 15.0
    commercial_hub: float = 15.0
    healthcare: float = 15.0
    education: float = 10.0
    industrial_proximity: float = 10.0
    railway_connectivity: float = 15.0

    def to_dict(self) -> Dict[str, float]:
        return {
            "highway_access": self.highway_access,
            "metro_transit": self.metro_transit,
            "commercial_hub": self.commercial_hub,
            "healthcare": self.healthcare,
            "education": self.education,
            "industrial_proximity": self.industrial_proximity,
            "railway_connectivity": self.railway_connectivity,
        }


@dataclass
class RiskWeightsConfig:
    """Weights for composite risk scoring (sum = 100.0)."""
    environmental_hazard: float = 30.0
    regulatory_zoning: float = 25.0
    infrastructure_deficit: float = 20.0
    financial_sensitivity: float = 15.0
    data_uncertainty: float = 10.0

    def to_dict(self) -> Dict[str, float]:
        return {
            "environmental_hazard": self.environmental_hazard,
            "regulatory_zoning": self.regulatory_zoning,
            "infrastructure_deficit": self.infrastructure_deficit,
            "financial_sensitivity": self.financial_sensitivity,
            "data_uncertainty": self.data_uncertainty,
        }


@dataclass
class ScenarioConfig:
    """Configuration parameters for a single investment scenario."""
    name: str = "Balanced Baseline"
    template_type: ScenarioTemplateType = ScenarioTemplateType.BALANCED
    acquisition_budget_cr: float = 40.0
    target_fsi: float = 1.75
    construction_cost_sqft: float = 2600.0
    projected_selling_price_sqft: float = 6500.0
    annual_interest_rate_pct: float = 8.5
    development_duration_months: int = 28
    risk_aversion_factor: float = 0.5
    user_assumptions: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OptimizationConfig:
    """Settings for portfolio and spatial selection optimization."""
    budget_cr: float = 40.0
    run_qaoa: bool = False
    qaoa_depth: int = 1
    shots: int = 1024
    classical_solvers: List[str] = field(default_factory=lambda: [
        "highs_milp",
        "greedy",
        "simulated_annealing",
    ])
    penalty_multiplier: Optional[float] = None
    seed: int = 42


@dataclass
class IntelligenceConfig:
    """Master configuration for the unified intelligence engine."""
    enable_qml_predictions: bool = True
    default_qml_model: QMLModelType = QMLModelType.VQC
    suitability_weights: SuitabilityWeightsConfig = field(default_factory=SuitabilityWeightsConfig)
    risk_weights: RiskWeightsConfig = field(default_factory=RiskWeightsConfig)
    default_scenario: ScenarioConfig = field(default_factory=ScenarioConfig)
    optimization_defaults: OptimizationConfig = field(default_factory=OptimizationConfig)
    require_human_review_threshold: float = 70.0  # Suitability score above which human signoff is flagged

