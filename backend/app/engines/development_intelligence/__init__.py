"""
Phase 07 — Development & Engineering Intelligence Engine.
Public interface and entry point for statutory regulations, zoning permissibility,
buildable area estimation, 3D massing, construction cost modeling, and engineering planning.
"""

from __future__ import annotations

from .config import (
    DEFAULT_CONSERVATIVE_ROAD_WIDTH_M,
    MANDATORY_AMENITY_SPACE_PCT,
    MANDATORY_RG_OPEN_SPACE_PCT,
    ROAD_WIDTH_TIERS,
    SQFT_PER_ACRE,
    SQFT_PER_SQM,
    STATUTORY_REFERENCES,
)
from .development_registry import (
    StatutoryDevelopmentRegistry,
    get_development_registry,
    get_front_setback_meters,
    get_side_rear_setback_meters,
)
from .land_use_engine import LandUsePermissibilityEngine
from .provenance import DevelopmentProvenanceTracker
from .regulatory_engine import (
    DevelopmentRegulatoryEngine,
    get_regulatory_engine,
)
from .building_typology import (
    BuildingTypologyRegistry,
    TYPOLOGY_DEFINITIONS,
    get_typology_registry,
)
from .massing_engine import (
    Conceptual3DMassingEngine,
    convert_utm_ring_to_wgs84,
    convert_wgs84_ring_to_utm,
    create_canonical_parcel_polygon_utm,
    get_massing_engine,
)
from .scenario_validator import (
    DevelopmentScenarioValidator,
    get_scenario_validator,
)
from .scenario_generator import (
    DevelopmentScenarioGenerator,
    get_scenario_generator,
)
from .scenario_comparator import (
    DevelopmentScenarioComparator,
    get_scenario_comparator,
)
from .scenario_repository import (
    DevelopmentScenarioRepository,
    get_scenario_repository,
)
from .cost_rate_registry import (
    CostRateRegistry,
    DEFAULT_RATE_RECORDS,
    get_cost_rate_registry,
)
from .material_estimator import (
    MaterialQuantityEstimator,
    get_material_estimator,
)
from .labour_equipment_engine import (
    LabourEquipmentEngine,
    get_labour_equipment_engine,
)
from .construction_cost_engine import (
    ConstructionCostEngine,
    get_construction_cost_engine,
)
from .cost_scenario_engine import (
    CostScenarioEngine,
    get_cost_scenario_engine,
)
from .cost_repository import (
    ConstructionCostRepository,
    get_cost_repository,
)
from .project_calendar import (
    ProjectCalendarEngine,
    get_project_calendar_engine,
)
from .critical_path_engine import (
    CriticalPathEngine,
    CPMValidationError,
    get_critical_path_engine,
)
from .project_schedule_engine import (
    ProjectScheduleEngine,
    get_project_schedule_engine,
)
from .resource_scheduler import (
    ResourceSchedulerEngine,
    get_resource_scheduler_engine,
)
from .construction_cashflow_engine import (
    ConstructionCashFlowEngine,
    get_construction_cashflow_engine,
)
from .schedule_risk_engine import (
    ScheduleRiskSimulationEngine,
    get_schedule_risk_engine,
)
from .engineering_risk_engine import (
    EngineeringRiskEngine,
    get_engineering_risk_engine,
)
from .risk_scoring_engine import (
    RiskScoringEngine,
    get_risk_scoring_engine,
)
from .project_scenario_comparator import (
    ProjectScenarioComparator,
    get_project_scenario_comparator,
)
from .project_repository import (
    ProjectPlanningRepository,
    get_project_repository,
)
from .sustainability_engine import (
    SustainabilityEngine,
    get_sustainability_engine,
)
from .environmental_impact_engine import (
    EnvironmentalImpactEngine,
    get_environmental_impact_engine,
)
from .sustainability_scenario_engine import (
    SustainabilityScenarioEngine,
    get_sustainability_scenario_engine,
)
from .feasibility_decision_engine import (
    FeasibilityDecisionEngine,
    get_feasibility_decision_engine,
)
from .feasibility_scoring_engine import (
    FeasibilityScoringEngine,
    get_feasibility_scoring_engine,
)
from .feasibility_evidence_engine import (
    FeasibilityEvidenceEngine,
    get_feasibility_evidence_engine,
)
from .feasibility_scenario_comparator import (
    FeasibilityScenarioComparator,
    get_feasibility_scenario_comparator,
)
from .feasibility_repository import (
    FeasibilityRepository,
    get_feasibility_repository,
)
from .unified_feasibility_engine import (
    UnifiedFeasibilityEngine,
    get_unified_feasibility_engine,
)
from .schemas import (
    AreaCalculationBasis,
    BuildableAreaBreakdown,
    BuildableAreaDeductions,
    BuildingBlockMassing,
    BuildingTypologyEnum,
    ComponentCostItem,
    ComprehensiveCostEstimateResponse,
    ComprehensiveProjectPlanResponse,
    ConstructionCashFlowPlan,
    ConstructionCostBreakdown,
    ConstructionRateRecord,
    CostCompareRequest,
    CostComponentCategory,
    CostEstimateRequest,
    CostProvenanceTier,
    CostReportRequest,
    CostScenarioTierItem,
    DelaySimulationRequest,
    DevelopmentScenario,
    DevelopmentScenarioProposal,
    EngineeringRiskDimension,
    EngineeringRiskRecord,
    EngineeringRiskRegister,
    FSIEntitlementBreakdown,
    GroundCoverageNorms,
    HeightRestrictionDetails,
    LabourEquipmentItem,
    LabourEquipmentReport,
    LabourEstimateRequest,
    LandUsePermissibilityRecord,
    LandUseZone,
    MassingBlockType,
    MaterialEstimateRequest,
    MaterialQuantityEstimate,
    MaterialQuantityItem,
    MaterialQuantityReport,
    MilestoneRecord,
    MonteCarloDelaySimulationResult,
    MonthlyCashFlowItem,
    PermissibilityStatus,
    PlanningAuthority,
    ProjectCalendarConfig,
    ProjectCompareRequest,
    ProjectReportRequest,
    ProjectScheduleMilestone,
    ProjectSchedulePlan,
    ProjectScheduleRequest,
    ProjectStage,
    RegulatoryConfidence,
    RegulatoryParameterRecord,
    RegulatoryProfileResponse,
    ResourceUtilizationSnapshot,
    RiskAssessmentRequest,
    RiskSeverityTier,
    ScenarioComparisonReport,
    ScenarioCompareRequest,
    ScenarioGenerateRequest,
    ScenarioMassingGeoJSONResponse,
    ScenarioUpdateRequest,
    ScenarioValidationResult,
    ScenarioValidationStatus,
    ScheduleTask,
    SensitivityAnalysisReport,
    SensitivityVariableImpact,
    SetbackRequirements,
    SustainabilityMetrics,
    TaskStatus,
    TaxTreatment,
    TypologyParameters,
    ZoningAssessmentResponse,
    # Phase 07.6 Schemas
    FeasibilityClassificationEnum,
    WaterSustainabilityProfile,
    EnergySustainabilityProfile,
    GreenSpaceEnvironmentalProfile,
    ConstructionSustainabilityProfile,
    SustainabilityAssessmentResult,
    EmissionFactorRecord,
    EnvironmentalImpactReport,
    SustainabilityScenarioVariant,
    FeasibilityDimensionResult,
    DataCompletenessReport,
    UnifiedFeasibilityAssessment,
    ParetoTradeoffItem,
    ParetoComparisonReport,
    FeasibilityScoringConfig,
    UnifiedFeasibilityRequest,
    SustainabilityAnalyzeRequest,
    FeasibilityReportRequest,
    FeasibilityCompareRequest,
)
from .zoning_engine import ZoningIntelligenceEngine

__all__ = [
    # Config
    "SQFT_PER_ACRE",
    "SQFT_PER_SQM",
    "STATUTORY_REFERENCES",
    "ROAD_WIDTH_TIERS",
    "DEFAULT_CONSERVATIVE_ROAD_WIDTH_M",
    "MANDATORY_RG_OPEN_SPACE_PCT",
    "MANDATORY_AMENITY_SPACE_PCT",
    # Enums
    "PlanningAuthority",
    "LandUseZone",
    "PermissibilityStatus",
    "BuildingTypologyEnum",
    "RegulatoryConfidence",
    "RiskSeverityTier",
    "MassingBlockType",
    "ScenarioValidationStatus",
    "AreaCalculationBasis",
    "CostProvenanceTier",
    "TaxTreatment",
    "CostComponentCategory",
    # Schemas
    "RegulatoryParameterRecord",
    "FSIEntitlementBreakdown",
    "SetbackRequirements",
    "GroundCoverageNorms",
    "HeightRestrictionDetails",
    "LandUsePermissibilityRecord",
    "ZoningAssessmentResponse",
    "RegulatoryProfileResponse",
    "BuildableAreaDeductions",
    "BuildableAreaBreakdown",
    "DevelopmentScenarioProposal",
    "ConstructionCostBreakdown",
    "MaterialQuantityEstimate",
    "ProjectScheduleMilestone",
    "ProjectSchedulePlan",
    "EngineeringRiskDimension",
    "SustainabilityMetrics",
    "TypologyParameters",
    "BuildingBlockMassing",
    "DevelopmentScenario",
    "ScenarioValidationResult",
    "ScenarioMassingGeoJSONResponse",
    "ScenarioComparisonReport",
    "ScenarioGenerateRequest",
    "ScenarioUpdateRequest",
    "ScenarioCompareRequest",
    "ConstructionRateRecord",
    "ComponentCostItem",
    "MaterialQuantityItem",
    "MaterialQuantityReport",
    "LabourEquipmentItem",
    "LabourEquipmentReport",
    "CostScenarioTierItem",
    "SensitivityVariableImpact",
    "SensitivityAnalysisReport",
    "ComprehensiveCostEstimateResponse",
    "CostEstimateRequest",
    "MaterialEstimateRequest",
    "LabourEstimateRequest",
    "CostCompareRequest",
    "CostReportRequest",
    # Phase 07.5 Schemas
    "TaskStatus",
    "ProjectStage",
    "ScheduleTask",
    "ProjectCalendarConfig",
    "MilestoneRecord",
    "ResourceUtilizationSnapshot",
    "MonthlyCashFlowItem",
    "ConstructionCashFlowPlan",
    "MonteCarloDelaySimulationResult",
    "EngineeringRiskRecord",
    "EngineeringRiskRegister",
    "ComprehensiveProjectPlanResponse",
    "ProjectScheduleRequest",
    "DelaySimulationRequest",
    "RiskAssessmentRequest",
    "ProjectCompareRequest",
    "ProjectReportRequest",
    # Engines & Accessors
    "StatutoryDevelopmentRegistry",
    "get_development_registry",
    "get_front_setback_meters",
    "get_side_rear_setback_meters",
    "LandUsePermissibilityEngine",
    "ZoningIntelligenceEngine",
    "DevelopmentRegulatoryEngine",
    "get_regulatory_engine",
    "DevelopmentProvenanceTracker",
    "BuildingTypologyRegistry",
    "get_typology_registry",
    "TYPOLOGY_DEFINITIONS",
    "Conceptual3DMassingEngine",
    "get_massing_engine",
    "create_canonical_parcel_polygon_utm",
    "convert_wgs84_ring_to_utm",
    "convert_utm_ring_to_wgs84",
    "DevelopmentScenarioValidator",
    "get_scenario_validator",
    "DevelopmentScenarioGenerator",
    "get_scenario_generator",
    "DevelopmentScenarioComparator",
    "get_scenario_comparator",
    "DevelopmentScenarioRepository",
    "get_scenario_repository",
    "CostRateRegistry",
    "get_cost_rate_registry",
    "DEFAULT_RATE_RECORDS",
    "MaterialQuantityEstimator",
    "get_material_estimator",
    "LabourEquipmentEngine",
    "get_labour_equipment_engine",
    "ConstructionCostEngine",
    "get_construction_cost_engine",
    "CostScenarioEngine",
    "get_cost_scenario_engine",
    "ConstructionCostRepository",
    "get_cost_repository",
    # Phase 07.5 Engines
    "ProjectCalendarEngine",
    "get_project_calendar_engine",
    "CriticalPathEngine",
    "CPMValidationError",
    "get_critical_path_engine",
    "ProjectScheduleEngine",
    "get_project_schedule_engine",
    "ResourceSchedulerEngine",
    "get_resource_scheduler_engine",
    "ConstructionCashFlowEngine",
    "get_construction_cashflow_engine",
    "ScheduleRiskSimulationEngine",
    "get_schedule_risk_engine",
    "EngineeringRiskEngine",
    "get_engineering_risk_engine",
    "RiskScoringEngine",
    "get_risk_scoring_engine",
    "ProjectScenarioComparator",
    "get_project_scenario_comparator",
    "ProjectPlanningRepository",
    "get_project_repository",
    # Phase 07.6 Engines
    "SustainabilityEngine",
    "get_sustainability_engine",
    "EnvironmentalImpactEngine",
    "get_environmental_impact_engine",
    "SustainabilityScenarioEngine",
    "get_sustainability_scenario_engine",
    "FeasibilityDecisionEngine",
    "get_feasibility_decision_engine",
    "FeasibilityScoringEngine",
    "get_feasibility_scoring_engine",
    "FeasibilityEvidenceEngine",
    "get_feasibility_evidence_engine",
    "FeasibilityScenarioComparator",
    "get_feasibility_scenario_comparator",
    "FeasibilityRepository",
    "get_feasibility_repository",
    "UnifiedFeasibilityEngine",
    "get_unified_feasibility_engine",
    # Phase 07.6 Schemas
    "FeasibilityClassificationEnum",
    "WaterSustainabilityProfile",
    "EnergySustainabilityProfile",
    "GreenSpaceEnvironmentalProfile",
    "ConstructionSustainabilityProfile",
    "SustainabilityAssessmentResult",
    "EmissionFactorRecord",
    "EnvironmentalImpactReport",
    "SustainabilityScenarioVariant",
    "FeasibilityDimensionResult",
    "DataCompletenessReport",
    "UnifiedFeasibilityAssessment",
    "ParetoTradeoffItem",
    "ParetoComparisonReport",
    "FeasibilityScoringConfig",
    "UnifiedFeasibilityRequest",
    "SustainabilityAnalyzeRequest",
    "FeasibilityReportRequest",
    "FeasibilityCompareRequest",
]

