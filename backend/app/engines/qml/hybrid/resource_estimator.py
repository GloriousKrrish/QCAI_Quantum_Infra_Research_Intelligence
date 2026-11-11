"""
resource_estimator.py - Pre-Flight Resource & Complexity Estimator for Hybrid Pipelines.

Calculates circuit depth, gate counts, qubit allocations, parameter ratios,
circuit evaluation volumes, and memory requirements before running simulations.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
import numpy as np

from .config import (
    HybridArchitectureConfig,
    HybridArchitectureType,
    ResourceEstimationLimits,
)
from .pipeline import HybridPipeline
from .quantum_layers import HybridQuantumLayer
from .classical_layers import ClassicalDenseLayer


class HybridResourceEstimator:
    """
    Evaluates computational resources, simulation complexity, and potential bottlenecks.
    """

    @classmethod
    def estimate(
        cls,
        pipeline: HybridPipeline,
        sample_count: int = 60,
        max_iter: int = 50,
        shots: Optional[int] = None,
        limits: Optional[ResourceEstimationLimits] = None,
    ) -> Dict[str, Any]:
        """
        Computes static and dynamic simulation complexity metrics.
        """
        lim = limits or ResourceEstimationLimits()
        warnings: List[str] = []
        recommendations: List[str] = []

        # 1. Quantum metrics
        q_layers = pipeline.quantum_layers
        num_qubits = max((ql.num_qubits for ql in q_layers), default=0)

        total_q_params = sum(ql.param_count for ql in q_layers)
        total_c_params = sum(cl.param_count for cl in pipeline.classical_layers)
        total_params = total_q_params + total_c_params

        # Build sample circuit to measure actual compiled gate ops
        sample_depth = 0
        total_gates = 0
        two_q_gates = 0

        for ql in q_layers:
            dummy_x = np.zeros(ql.num_qubits)
            qc = ql.build_sample_circuit(dummy_x)
            sample_depth += qc.depth()
            ops = qc.count_ops()
            total_gates += sum(ops.values())
            two_q_gates += sum(cnt for op, cnt in ops.items() if op in ("cx", "cz", "swap", "rzz", "cp"))

        # 2. Dynamic Circuit Evaluation Estimation
        # In Parameter-Shift rule: each quantum parameter requires 2 shifted evaluations per sample
        evals_per_sample = 1 + (2 * total_q_params if total_q_params > 0 else 0)
        evals_per_epoch = sample_count * evals_per_sample
        total_evals = max_iter * evals_per_epoch

        # 3. Memory estimation (Statevector 2^n * 16 bytes)
        statevector_bytes = (2 ** num_qubits) * 16 if num_qubits > 0 else 0
        memory_mb = round((statevector_bytes * 10) / (1024 * 1024) + 5.0, 2)  # Include working buffers

        # 4. Warnings and complexity classification
        if num_qubits > lim.hard_qubit_limit:
            warnings.append(f"Qubit count ({num_qubits}) exceeds hard limit of {lim.hard_qubit_limit}.")
        elif num_qubits > lim.max_interactive_qubits:
            warnings.append(f"Qubit count ({num_qubits}) exceeds interactive limit ({lim.max_interactive_qubits}). Simulation may take > 10s.")

        if sample_depth > lim.max_circuit_depth_warn:
            warnings.append(f"Circuit depth ({sample_depth}) is high. Risk of barren plateau and vanishing gradients.")
            recommendations.append("Consider reducing the number of repetitions or using a hardware-efficient ansatz.")

        if total_params > lim.max_total_parameters_warn:
            warnings.append(f"High total parameter count ({total_params}). Training convergence may be slow.")

        if shots is not None and shots > lim.max_shots_per_eval_warn:
            warnings.append(f"Shot count ({shots}) is high for local CPU simulation.")
            recommendations.append("Consider using exact Statevector mode for deterministic fast training.")

        if total_evals > 25000:
            complexity_level = "Critical"
            recommendations.append("Reduce sample count or max iterations for interactive responsiveness.")
        elif total_evals > 5000:
            complexity_level = "Heavy"
        elif total_evals > 1000:
            complexity_level = "Moderate"
        else:
            complexity_level = "Light"

        return {
            "num_qubits": num_qubits,
            "circuit_depth": sample_depth,
            "total_quantum_gates": total_gates,
            "two_qubit_gates": two_q_gates,
            "trainable_quantum_parameters": total_q_params,
            "classical_parameters": total_c_params,
            "total_trainable_parameters": total_params,
            "circuit_evaluations_per_epoch": evals_per_epoch,
            "total_estimated_circuit_evaluations": total_evals,
            "estimated_memory_mb": memory_mb,
            "simulation_complexity_level": complexity_level,
            "warnings": warnings,
            "recommendations": recommendations,
        }

