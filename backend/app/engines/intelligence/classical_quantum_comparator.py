"""
classical_quantum_comparator.py - Comparative Synthesis for Classical & Quantum Models.

Phase 05.8 Intelligence Integration Layer:
Generates side-by-side comparative matrices, agreement indices, and scientific
narratives contrasting classical baselines with quantum models and solvers.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Any
from .schemas import (
    QMLPredictionResult,
    PortfolioOptimizationResponse,
    SolverSolutionDetail,
)


class ClassicalQuantumComparator:
    """
    Evaluates convergence, performance metrics, and conceptual divergence
    between classical methods and simulated quantum algorithms.
    """

    @classmethod
    def compare_ml_predictions(
        cls,
        qml_result: QMLPredictionResult,
    ) -> Dict[str, Any]:
        """
        Synthesizes a comparative matrix between QML inference and the classical baseline.
        """
        prob_diff = abs(qml_result.prediction_probability - qml_result.classical_baseline_probability)
        agreement = qml_result.model_agreement

        if agreement:
            narrative = (
                f"Both {qml_result.model_type.upper()} and Classical Baseline agree on class "
                f"'{qml_result.predicted_label}'. Probability divergence is {prob_diff * 100.0:.1f}%. "
                "The quantum ansatz aligns with the classical decision boundary."
            )
        else:
            narrative = (
                f"Divergence detected: {qml_result.model_type.upper()} predicted '{qml_result.predicted_label}' "
                f"({qml_result.prediction_probability * 100.0:.1f}%) whereas Classical Baseline predicted "
                f"'{qml_result.classical_baseline_prediction}' ({qml_result.classical_baseline_probability * 100.0:.1f}%). "
                "Higher expressivity or parameterized entanglement topology captured non-linear boundary characteristics."
            )

        return {
            "task": qml_result.task,
            "quantum_model": qml_result.model_type.upper(),
            "quantum_prediction": qml_result.predicted_label,
            "quantum_confidence_pct": round(qml_result.prediction_probability * 100.0, 1),
            "classical_model": "Logistic Regression / Random Forest",
            "classical_prediction": qml_result.classical_baseline_prediction,
            "classical_confidence_pct": round(qml_result.classical_baseline_probability * 100.0, 1),
            "models_agree": agreement,
            "confidence_divergence_pct": round(prob_diff * 100.0, 1),
            "comparative_narrative": narrative,
            "hardware_disclosure": qml_result.simulation_backend,
        }

    @classmethod
    def compare_portfolio_solvers(
        cls,
        opt_response: PortfolioOptimizationResponse,
    ) -> Dict[str, Any]:
        """
        Contrasts the exact classical MILP solution against QAOA quantum approximate solution.
        """
        classical = opt_response.classical_optimal
        qaoa = opt_response.qaoa_solution

        if not qaoa:
            return {
                "status": "QAOA_NOT_TRIGGERED",
                "message": "QAOA simulation was not requested. Classical exact solution is available.",
                "classical_optimal": classical.model_dump(),
            }

        overlap_parcels = list(set(classical.selected_parcel_ids).intersection(set(qaoa.selected_parcel_ids)))
        jaccard_similarity = len(overlap_parcels) / max(1, len(set(classical.selected_parcel_ids).union(set(qaoa.selected_parcel_ids))))

        runtime_ratio = round(qaoa.solve_time_ms / max(0.01, classical.solve_time_ms), 1)

        if opt_response.solver_concurrence:
            narrative = (
                f"Complete solver concurrence: QAOA (p={1}) matched HiGHS MILP optimal portfolio "
                f"identifying {len(classical.selected_parcel_ids)} parcels. "
                f"Approximation ratio is {qaoa.approximation_ratio:.3f}."
            )
        else:
            narrative = (
                f"Sub-optimal convergence: QAOA achieved an approximation ratio of {qaoa.approximation_ratio:.3f} "
                f"with {jaccard_similarity * 100.0:.0f}% parcel selection overlap. "
                f"Classical HiGHS solved in {classical.solve_time_ms:.1f}ms vs {qaoa.solve_time_ms:.1f}ms for QAOA CPU simulation."
            )

        return {
            "candidate_count": opt_response.candidate_count,
            "budget_cr": opt_response.budget_cr,
            "classical_solver": classical.solver_name,
            "classical_spent_cr": classical.total_spent_cr,
            "classical_roi_pct": classical.unpenalized_roi_objective,
            "classical_is_feasible": classical.is_feasible,
            "qaoa_solver": qaoa.solver_name,
            "qaoa_spent_cr": qaoa.total_spent_cr,
            "qaoa_roi_pct": qaoa.unpenalized_roi_objective,
            "qaoa_is_feasible": qaoa.is_feasible,
            "qaoa_optimality_gap": qaoa.optimality_gap,
            "qaoa_approximation_ratio": qaoa.approximation_ratio,
            "solvers_agree": opt_response.solver_concurrence,
            "jaccard_portfolio_overlap": round(jaccard_similarity, 3),
            "runtime_ratio_qaoa_over_classical": runtime_ratio,
            "comparative_narrative": narrative,
            "hardware_disclosure": qaoa.hardware_disclaimer,
        }

