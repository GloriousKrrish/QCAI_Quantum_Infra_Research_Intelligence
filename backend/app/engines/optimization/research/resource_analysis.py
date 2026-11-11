"""
resource_analysis.py - Quantum Circuit Resource & Asymptotic Complexity Profiler.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Profiles circuit gate depth, 1-qubit/2-qubit gate counts, parameter space dimensionality,
and statevector simulation memory footprints across variable count N and QAOA depth p.

Exposes:
  - Exact qubit allocation (N qubits for N binary variables)
  - QUBO density and 2-qubit RZZ/CX entanglement gate scaling
  - 2p variational parameter count
  - Exponential classical statevector memory requirement: 2^N * 16 bytes
  - Workstation memory exhaustion warnings and NISQ decoherence risks
"""

from __future__ import annotations
import uuid
from typing import Dict, List, Optional, Tuple, Any
import numpy as np

from ..qubo.qubo_model import QUBOModel
from ..qubo.qubo_ising_converter import QUBOToIsingConverter
from ..quantum.qaoa_circuit_builder import QAOACircuitBuilder
from .config import OptimizationResourceConfig
from .schemas import OptimizationResourceResponse, OptimizationResourceRecord
from .instance_generator import ControlledProblemGenerator, OptimizationProblemType


class OptimizationResourceProfiler:
    """
    Computes rigorous circuit resource budgets and theoretical complexity limits.
    """

    @classmethod
    def profile_resources(
        cls,
        config: Optional[OptimizationResourceConfig] = None,
    ) -> OptimizationResourceResponse:
        cfg = config or OptimizationResourceConfig()
        exp_id = f"res_prof_{uuid.uuid4().hex[:8]}"

        records: List[OptimizationResourceRecord] = []

        for n in cfg.variable_counts:
            # Generate a standard dense portfolio instance to evaluate realistic connectivity
            inst = ControlledProblemGenerator.generate(
                problem_type=OptimizationProblemType.PORTFOLIO,
                n_variables=n,
                seed=42,
            )
            qubo = inst.qubo
            ising = QUBOToIsingConverter.convert(qubo)

            # Compute QUBO density
            q_mat = qubo.to_dense_matrix()
            total_possible_pairs = n * (n + 1) // 2
            nonzero_entries = int(np.count_nonzero(np.triu(q_mat)))
            density = float(nonzero_entries / max(1, total_possible_pairs))

            # Statevector memory footprint: 2^n complex128 numbers (16 bytes each)
            statevector_bytes = (2 ** n) * 16

            for p in cfg.depth_range:
                builder = QAOACircuitBuilder(ising_model=ising, depth_p=p)
                c_meta = builder.get_circuit_metadata()

                two_q_gates = c_meta.rzz_count + c_meta.cx_count
                single_q_gates = c_meta.rx_count + c_meta.rz_count + c_meta.gate_counts.get("h", n)
                total_gates = two_q_gates + single_q_gates
                c_depth = c_meta.circuit_depth
                param_count = 2 * p

                # Formulate complexity warning
                warning: Optional[str] = None
                if n >= 24:
                    warning = f"CRITICAL MEMORY: Statevector requires {statevector_bytes / (1024*1024):.1f} MB RAM. Beyond CPU workstation limits."
                elif n >= 18:
                    warning = f"HIGH MEMORY: Statevector requires {statevector_bytes / (1024*1024):.2f} MB RAM. Classical simulation slows substantially."
                elif c_depth >= 60:
                    warning = f"HIGH CIRCUIT DEPTH (depth={c_depth}): Cumulative 2-qubit gate error (>1% per CNOT) on NISQ hardware will induce severe state decoherence."

                records.append(
                    OptimizationResourceRecord(
                        n_variables=n,
                        depth_p=p,
                        qubits_allocated=n,
                        qubo_density=round(density, 4),
                        circuit_depth=c_depth,
                        single_qubit_gates=single_q_gates,
                        two_qubit_gates=two_q_gates,
                        total_gates=total_gates,
                        parameter_count=param_count,
                        statevector_memory_bytes=statevector_bytes,
                        theoretical_complexity_warning=warning,
                    )
                )

        summary = (
            f"Resource profiling completed for variable dimensions N in {cfg.variable_counts} "
            f"and QAOA depths p in {cfg.depth_range}. "
            f"Gate counts scale quadratically O(p * N^2) due to pairwise Ising interactions. "
            f"Classical simulation memory scales exponentially as 2^N * 16 bytes. "
            f"For N >= 18, CPU statevector simulations experience exponential slowdown."
        )

        disclaimer = (
            "All resource projections reflect local classical CPU simulation limits via Qiskit Aer. "
            "Physical quantum execution would be subject to coherence time (T1/T2) and 2-qubit gate fidelities."
        )

        return OptimizationResourceResponse(
            experiment_id=exp_id,
            records=records,
            scalability_summary=summary,
            disclaimer=disclaimer,
        )

