"""
fidelity_kernel.py - Quantum State Transition & Fidelity Kernel Engine.

Mathematical Formulation:
Given quantum feature states |ϕ(x_i)> = U_ϕ(x_i)|0>^⊗n and |ϕ(x_j)> = U_ϕ(x_j)|0>^⊗n,
the quantum fidelity kernel is defined as:
    K(x_i, x_j) = |<ϕ(x_i) | ϕ(x_j)>|^2
                = |<0^⊗n | U_ϕ^†(x_i) U_ϕ(x_j) | 0^⊗n>|^2 ∈ [0, 1]

Properties:
  - Bounded: 0 ≤ K(x_i, x_j) ≤ 1
  - Normalization: K(x_i, x_i) = 1.0 (pure state self-overlap)
  - Symmetry: K(x_i, x_j) = K(x_j, x_i)
"""

from __future__ import annotations
from typing import Dict, Any, Optional, Tuple, List
import time
import numpy as np

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

from .config import FidelityKernelConfig
from .feature_map import BaseQuantumFeatureMap
from .kernel_cache import KernelCache


class QuantumFidelityKernel:
    """
    Evaluates transition fidelity between pairs of quantum feature states.
    """

    def __init__(
        self,
        feature_map: BaseQuantumFeatureMap,
        config: Optional[FidelityKernelConfig] = None,
        cache: Optional[KernelCache] = None,
    ):
        self.feature_map = feature_map
        self.config = config or FidelityKernelConfig()
        self.cache = cache if cache is not None else KernelCache(enabled=self.config.use_cache)
        self.mode = self.config.mode.lower()
        self.shots = self.config.shots or 1024
        self.seed = self.config.seed
        self.circuit_evaluations_count = 0

    @property
    def config_hash(self) -> str:
        """Unique signature of feature map and kernel configuration for caching."""
        return (
            f"{self.feature_map.name}_{self.feature_map.num_qubits}_"
            f"{self.feature_map.repetitions}_{self.feature_map.entanglement}_"
            f"{self.mode}_{self.shots if self.mode == 'shots' else 'exact'}"
        )

    def evaluate_statevector(self, x1: np.ndarray, x2: np.ndarray) -> float:
        """
        Exact Statevector inner product fidelity: |<ψ_1 | ψ_2>|^2.
        Fast, zero shot-noise, deterministic.
        """
        # If identical samples, return exactly 1.0
        if np.allclose(x1, x2, atol=1e-8):
            return 1.0

        qc1 = self.feature_map.build_circuit(x1)
        qc2 = self.feature_map.build_circuit(x2)
        self.circuit_evaluations_count += 2

        sv1 = Statevector(qc1)
        sv2 = Statevector(qc2)

        overlap = np.vdot(sv1.data, sv2.data)
        fidelity = float(np.abs(overlap) ** 2)
        return max(0.0, min(1.0, fidelity))

    def evaluate_shots(
        self,
        x1: np.ndarray,
        x2: np.ndarray,
        shots_override: Optional[int] = None,
        seed_override: Optional[int] = None,
    ) -> Tuple[float, int, int]:
        """
        Estimates fidelity via AerSimulator by measuring all-zero probability in:
          |0>^⊗n ── [ U_ϕ(x_2) ] ── [ U_ϕ^†(x_1) ] ── (Measure |00...0>)
          
        Returns:
          (fidelity, zero_counts, total_shots)
        """
        active_shots = shots_override or self.shots
        active_seed = seed_override or self.seed

        # If identical, circuit is exact identity: returns 1.0
        if np.allclose(x1, x2, atol=1e-8):
            return 1.0, active_shots, active_shots

        n = self.feature_map.num_qubits
        qc2 = self.feature_map.build_circuit(x2)
        qc1 = self.feature_map.build_circuit(x1)
        self.circuit_evaluations_count += 1

        # Composite circuit: U_2 followed by U_1^dagger
        test_circuit = QuantumCircuit(n, name="fidelity_test")
        test_circuit.compose(qc2, inplace=True)
        test_circuit.compose(qc1.inverse(), inplace=True)
        test_circuit.measure_all()

        backend = AerSimulator(seed_simulator=active_seed)
        res = backend.run(test_circuit, shots=active_shots).result()
        counts = res.get_counts()

        all_zeros = "0" * n
        zero_count = counts.get(all_zeros, 0)
        fidelity = float(zero_count / active_shots)
        return max(0.0, min(1.0, fidelity)), zero_count, active_shots

    def evaluate_pair(self, x1: np.ndarray, x2: np.ndarray) -> float:
        """
        Evaluates fidelity between x1 and x2 with automatic caching.
        """
        cache_key = self.cache.make_key(x1, x2, self.config_hash, symmetric=True)
        cached_val = self.cache.get(cache_key)
        if cached_val is not None:
            return cached_val

        if self.mode == "shots":
            val, _, _ = self.evaluate_shots(x1, x2)
        else:
            val = self.evaluate_statevector(x1, x2)

        self.cache.put(cache_key, val)
        return val

    # Alias for API compatibility
    evaluate = evaluate_pair

    def compare_statevector_vs_shots(
        self,
        x1: np.ndarray,
        x2: np.ndarray,
        shot_levels: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """
        Scientifically compares exact statevector fidelity against shot-based estimates.
        """
        shots_to_test = shot_levels or [500, 2000, 8192]
        exact_fid = self.evaluate_statevector(x1, x2)

        results = []
        for s in shots_to_test:
            t0 = time.perf_counter()
            s_fid, zero_cnt, total_s = self.evaluate_shots(x1, x2, shots_override=s)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            diff = abs(exact_fid - s_fid)
            results.append({
                "shots": s,
                "shot_fidelity": round(s_fid, 5),
                "zero_counts": zero_cnt,
                "discrepancy": round(diff, 6),
                "within_standard_error": bool(diff < 3.0 / np.sqrt(s)),
                "elapsed_ms": round(elapsed_ms, 2),
            })

        return {
            "num_qubits": self.feature_map.num_qubits,
            "feature_map": self.feature_map.name,
            "exact_statevector_fidelity": round(exact_fid, 6),
            "shot_comparisons": results,
        }
