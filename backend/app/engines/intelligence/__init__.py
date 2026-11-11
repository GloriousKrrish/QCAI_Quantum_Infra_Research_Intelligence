"""
backend.app.engines.intelligence - Unified Quantum-Classical Real Estate Intelligence Engine.

Phase 05.8 Master Integration Layer:
Connects geospatial intelligence, real estate feasibility, quantum ML models,
quantum optimization (QAOA & classical exact solvers), and decision reporting.
"""

from .config import (
    IntelligenceTaskType,
    QMLModelType,
    ScenarioTemplateType,
    DataSourceTier,
    DecisionRecommendationType,
    RiskLevel,
    SuitabilityWeightsConfig,
    RiskWeightsConfig,
    ScenarioConfig,
    OptimizationConfig,
    IntelligenceConfig,
)
from .schemas import (
    IntelligenceHealthResponse,
    NormalizedParcelData,
    ParcelFeatureVector,
    SuitabilityEvaluationResponse,
    RiskEvaluationResponse,
    FinancialScenarioRecord,
    FinancialScenarioResponse,
    ScenarioComparisonRequest,
    ScenarioComparisonResponse,
    QMLPredictionResult,
    PortfolioCandidateItem,
    PortfolioOptimizationRequest,
    SolverSolutionDetail,
    PortfolioOptimizationResponse,
    ParcelEvaluationRequest,
    BatchParcelEvaluationRequest,
    DecisionExplanationFactor,
    DecisionReportResponse,
    ExecutionTraceRecord,
)
from .data_normalizer import IntelligenceDataNormalizer
from .feature_builder import IntelligenceFeatureBuilder
from .suitability_pipeline import SuitabilityIntelligencePipeline
from .risk_pipeline import RiskIntelligencePipeline
from .financial_pipeline import FinancialIntelligencePipeline
from .qml_integration import QMLIntelligenceAdapter
from .optimization_integration import OptimizationIntelligenceAdapter, DEFAULT_CANDIDATE_PARCELS
from .classical_quantum_comparator import ClassicalQuantumComparator
from .scenario_engine import ScenarioIntelligenceEngine
from .decision_engine import DecisionIntelligenceEngine
from .provenance_validator import IntelligenceProvenanceValidator
from .orchestration import IntelligenceOrchestrator
from .report_generator import DecisionReportGenerator

__all__ = [
    # Config
    "IntelligenceTaskType",
    "QMLModelType",
    "ScenarioTemplateType",
    "DataSourceTier",
    "DecisionRecommendationType",
    "RiskLevel",
    "SuitabilityWeightsConfig",
    "RiskWeightsConfig",
    "ScenarioConfig",
    "OptimizationConfig",
    "IntelligenceConfig",
    # Schemas
    "IntelligenceHealthResponse",
    "NormalizedParcelData",
    "ParcelFeatureVector",
    "SuitabilityEvaluationResponse",
    "RiskEvaluationResponse",
    "FinancialScenarioRecord",
    "FinancialScenarioResponse",
    "ScenarioComparisonRequest",
    "ScenarioComparisonResponse",
    "QMLPredictionResult",
    "PortfolioCandidateItem",
    "PortfolioOptimizationRequest",
    "SolverSolutionDetail",
    "PortfolioOptimizationResponse",
    "ParcelEvaluationRequest",
    "BatchParcelEvaluationRequest",
    "DecisionExplanationFactor",
    "DecisionReportResponse",
    "ExecutionTraceRecord",
    # Engines & Pipelines
    "IntelligenceDataNormalizer",
    "IntelligenceFeatureBuilder",
    "SuitabilityIntelligencePipeline",
    "RiskIntelligencePipeline",
    "FinancialIntelligencePipeline",
    "QMLIntelligenceAdapter",
    "OptimizationIntelligenceAdapter",
    "DEFAULT_CANDIDATE_PARCELS",
    "ClassicalQuantumComparator",
    "ScenarioIntelligenceEngine",
    "DecisionIntelligenceEngine",
    "IntelligenceProvenanceValidator",
    "IntelligenceOrchestrator",
    "DecisionReportGenerator",
]

