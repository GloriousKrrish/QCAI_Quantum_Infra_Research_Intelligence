"""
report_generator.py - Automated Scientific Research Report Generator for QML Studies.

Phase 05.6 Scientific Validation:
Synthesizes structured, publication-grade experimental reports adhering strictly
to anti-quantum-washing standards and cautious scientific language.
"""

from __future__ import annotations
import time
from typing import Dict, Any, List, Optional
import qiskit
import qiskit_aer
import scipy
import sklearn

from .schemas import ResearchReport
from .experiment_registry import ResearchExperimentRegistry


class ScientificReportGenerator:
    """
    Synthesizes audit-grade research reports from completed experiment payloads.
    """

    @classmethod
    def generate_report(
        cls,
        experiment_id: str,
        title: str,
        research_question: str,
        hypothesis: str,
        dataset_name: str,
        dataset_provenance: str,
        sample_count: int,
        feature_count: int,
        model_configurations: Dict[str, Any],
        methodology: str,
        seeds: List[int],
        metrics_summary: Dict[str, Any],
        statistical_analysis: Dict[str, Any],
        resource_analysis: Dict[str, Any],
        robustness_analysis: Dict[str, Any],
        limitations: Optional[List[str]] = None,
        conclusion: Optional[str] = None,
    ) -> ResearchReport:
        """
        Creates a structured ResearchReport instance with software environment fingerprints.
        """
        rep_id = f"report_{time.strftime('%Y%m%d_%H%M%S')}"

        default_limitations = limitations or [
            "Evaluations executed via classical CPU statevector / shot emulation in Qiskit Aer, not physical QPUs.",
            "Sample sizes are constrained to maintain interactive responsiveness.",
            "Empirical results apply to the tested dataset topologies and cannot be generalized universally.",
            "Zero claims of quantum advantage or supremacy are made or implied.",
        ]

        # Formulate cautious conclusion if none provided
        if not conclusion:
            test_metric = metrics_summary.get("mean_test_metric", 0.0)
            p_val = statistical_analysis.get("p_value", 1.0)
            sig = statistical_analysis.get("significant", False)

            if sig and p_val < 0.05:
                conclusion_text = (
                    f"The experimental data provides evidence supporting the hypothesis on dataset '{dataset_name}' "
                    f"(p={p_val:.4f} < 0.05). However, this statistical difference reflects algorithmic inductive bias on "
                    f"small-scale simulations and does not constitute quantum advantage."
                )
            else:
                conclusion_text = (
                    f"The hypothesis is not conclusively supported by the experimental evidence on '{dataset_name}' "
                    f"(p={p_val:.4f} >= 0.05). Performance differences between tested architectures fall within expected "
                    f"sampling and initialization variability. Additional cross-domain testing is recommended."
                )
        else:
            conclusion_text = conclusion

        repro_dict = {
            "experiment_id": experiment_id,
            "seeds": seeds,
            "models": model_configurations,
            "dataset": dataset_name,
            "sample_count": sample_count,
            "qiskit": qiskit.__version__,
            "qiskit_aer": qiskit_aer.__version__,
        }
        repro_hash = ResearchExperimentRegistry.generate_reproducibility_hash(repro_dict)

        report = ResearchReport(
            report_id=rep_id,
            experiment_id=experiment_id,
            title=title,
            research_question=research_question,
            hypothesis=hypothesis,
            dataset_name=dataset_name,
            dataset_provenance=dataset_provenance,
            sample_count=sample_count,
            feature_count=feature_count,
            model_configurations=model_configurations,
            experimental_methodology=methodology,
            seeds_used=seeds,
            simulation_backend=f"Qiskit Aer {qiskit_aer.__version__} Classical Emulation (C++ Statevector)",
            metrics_summary=metrics_summary,
            statistical_tests=statistical_analysis,
            computational_resources=resource_analysis,
            robustness_analysis=robustness_analysis,
            limitations=default_limitations,
            reproducibility_hash=repro_hash,
            conclusion=conclusion_text,
            created_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        )

        return report

