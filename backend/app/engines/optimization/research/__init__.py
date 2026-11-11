"""
__init__.py - Phase 05.7 Quantum Optimization Research & Benchmarking Engine.

Exports:
  - Configuration classes and enums
  - Pydantic request and response schemas
  - ControlledProblemGenerator & ControlledInstance
  - SolverComparisonEngine
  - QAOADepthAnalyzer
  - ShotCountAnalyzer
  - PenaltySensitivityAnalyzer
  - ApproximationQualityEngine
  - OptimizationNoiseAnalyzer
  - ProblemScalingEngine
  - OptimizationResourceProfiler
  - OptimizationExperimentRegistry
  - OptimizationReportGenerator
"""

from .config import (
    OptimizationProblemType,
    OptimizationSolverType,
    QAOAStrategyType,
    OptimizationNoiseType,
    InstanceConfig,
    ScalingStudyConfig,
    QAOADepthConfig,
    ShotAnalysisConfig,
    PenaltyAnalysisConfig,
    SolverComparisonConfig,
    SolutionDistributionConfig,
    OptimizationNoiseConfig,
    OptimizationResourceConfig,
)

from .schemas import (
    OptimizationResearchHealthResponse,
    ScalingStudyRequest,
    ScalingDataPoint,
    ScalingStudyResponse,
    QAOADepthStudyRequest,
    DepthTrajectoryPoint,
    QAOADepthStudyResponse,
    ShotAnalysisRequest,
    ShotEvaluationPoint,
    ShotAnalysisResponse,
    PenaltyAnalysisRequest,
    PenaltyPoint,
    PenaltyAnalysisResponse,
    SolverComparisonRequest,
    SolverResultRecord,
    SolverComparisonResponse,
    SolutionDistributionRequest,
    DistributionStateRecord,
    SolutionDistributionResponse,
    OptimizationNoiseRequest,
    NoiseDegradationRecord,
    OptimizationNoiseResponse,
    OptimizationResourceRequest,
    OptimizationResourceRecord,
    OptimizationResourceResponse,
    OptimizationResearchReport,
    OptimizationExperimentSummary,
)

from .instance_generator import (
    ControlledProblemGenerator,
    ControlledInstance,
)

from .solver_comparison import (
    SolverComparisonEngine,
)

from .depth_analysis import (
    QAOADepthAnalyzer,
)

from .shot_analysis import (
    ShotCountAnalyzer,
)

from .penalty_analysis import (
    PenaltySensitivityAnalyzer,
)

from .approximation_analysis import (
    ApproximationQualityEngine,
)

from .noise_analysis import (
    OptimizationNoiseAnalyzer,
)

from .problem_scaling import (
    ProblemScalingEngine,
)

from .resource_analysis import (
    OptimizationResourceProfiler,
)

from .experiment_registry import (
    OptimizationExperimentRegistry,
    OptimizationExperimentRecord,
)

from .report_generator import (
    OptimizationReportGenerator,
)

__all__ = [
    # Configs
    "OptimizationProblemType",
    "OptimizationSolverType",
    "QAOAStrategyType",
    "OptimizationNoiseType",
    "InstanceConfig",
    "ScalingStudyConfig",
    "QAOADepthConfig",
    "ShotAnalysisConfig",
    "PenaltyAnalysisConfig",
    "SolverComparisonConfig",
    "SolutionDistributionConfig",
    "OptimizationNoiseConfig",
    "OptimizationResourceConfig",
    # Schemas
    "OptimizationResearchHealthResponse",
    "ScalingStudyRequest",
    "ScalingDataPoint",
    "ScalingStudyResponse",
    "QAOADepthStudyRequest",
    "DepthTrajectoryPoint",
    "QAOADepthStudyResponse",
    "ShotAnalysisRequest",
    "ShotEvaluationPoint",
    "ShotAnalysisResponse",
    "PenaltyAnalysisRequest",
    "PenaltyPoint",
    "PenaltyAnalysisResponse",
    "SolverComparisonRequest",
    "SolverResultRecord",
    "SolverComparisonResponse",
    "SolutionDistributionRequest",
    "DistributionStateRecord",
    "SolutionDistributionResponse",
    "OptimizationNoiseRequest",
    "NoiseDegradationRecord",
    "OptimizationNoiseResponse",
    "OptimizationResourceRequest",
    "OptimizationResourceRecord",
    "OptimizationResourceResponse",
    "OptimizationResearchReport",
    "OptimizationExperimentSummary",
    # Engines & Analyzers
    "ControlledProblemGenerator",
    "ControlledInstance",
    "SolverComparisonEngine",
    "QAOADepthAnalyzer",
    "ShotCountAnalyzer",
    "PenaltySensitivityAnalyzer",
    "ApproximationQualityEngine",
    "OptimizationNoiseAnalyzer",
    "ProblemScalingEngine",
    "OptimizationResourceProfiler",
    "OptimizationExperimentRegistry",
    "OptimizationExperimentRecord",
    "OptimizationReportGenerator",
]

