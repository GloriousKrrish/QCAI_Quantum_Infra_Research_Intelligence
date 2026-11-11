r"""
feature_map.py - Quantum Feature Maps for Quantum Kernel Learning.

Mathematical Foundations:
A quantum feature map embeds a classical feature vector x ∈ R^d into an
n-qubit quantum Hilbert space H = C^(2^n):
    |ϕ(x)> = U_ϕ(x) |0>^⊗n

Supported Feature Maps:
1. ZZFeatureMap (Havlíček et al., Nature 567, 209-212 (2019)):
   U_ϕ(x) = [ U_{ZZ}(x) U_Z(x) H^⊗n ]^R
   where:
     U_Z(x) = ⊗_{i=0}^{n-1} R_Z(2 x_i)
     U_{ZZ}(x) = ∏_{(i, j) \in E} exp(i 2 (π - x_i)(π - x_j) Z_i Z_j)
2. IQPFeatureMap:
   Instantaneous Quantum Polynomial feature map (reusing Phase 05.1 engine).
3. PauliFeatureMap:
   Configurable 1-local and 2-local Pauli tensor rotations (e.g. ['Z', 'ZZ'], ['X', 'XX']).
4. CustomFeatureMap:
   Configurable single-qubit rotations, entangling gates, and topologies.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Tuple, Dict, Any, Optional
import numpy as np

from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector

from backend.app.engines.qml.encoding.feature_maps import IQPFeatureMap
from .config import FeatureMapConfig


class BaseQuantumFeatureMap(ABC):
    """Abstract interface for parameterized quantum feature maps."""

    def __init__(
        self,
        num_qubits: int,
        repetitions: int = 1,
        entanglement: str = "linear",
        alpha: float = 1.0,
        name: str = "feature_map",
    ):
        if num_qubits < 1:
            raise ValueError(f"num_qubits must be >= 1, got {num_qubits}")
        if repetitions < 1:
            raise ValueError(f"repetitions must be >= 1, got {repetitions}")

        self.num_qubits = num_qubits
        self.repetitions = repetitions
        self.entanglement = entanglement.lower()
        self.alpha = float(alpha)
        self.name = name

    @property
    def feature_dimension(self) -> int:
        """Expected feature dimension before encoding (equal to num_qubits)."""
        return self.num_qubits

    def get_entanglement_pairs(self) -> List[Tuple[int, int]]:
        """Generates 2-qubit coupling pairs based on topology."""
        n = self.num_qubits
        if n < 2:
            return []

        if self.entanglement == "linear":
            return [(i, i + 1) for i in range(n - 1)]
        elif self.entanglement == "circular":
            pairs = [(i, i + 1) for i in range(n - 1)]
            if n > 2:
                pairs.append((n - 1, 0))
            return pairs
        elif self.entanglement == "full":
            return [(i, j) for i in range(n) for j in range(i + 1, n)]
        return [(i, i + 1) for i in range(n - 1)]

    def validate_and_align_features(self, x: np.ndarray) -> np.ndarray:
        """
        Validates feature vector. Ensures no silent truncation:
        If dim(x) > num_qubits, raises ValueError requiring PCA or more qubits.
        If dim(x) < num_qubits, pads with zeros.
        """
        arr = np.asarray(x, dtype=float).ravel()
        if not np.all(np.isfinite(arr)):
            raise ValueError("Input feature vector contains NaN or infinite values.")

        d = len(arr)
        n = self.num_qubits

        if d > n:
            raise ValueError(
                f"Feature dimension ({d}) exceeds num_qubits ({n}). "
                f"Silent truncation is forbidden. Please reduce dimensions via PCA "
                f"or increase num_qubits to at least {d}."
            )
        elif d < n:
            aligned = np.zeros(n, dtype=float)
            aligned[:d] = arr
            return aligned
        return arr

    @abstractmethod
    def build_circuit(self, x: np.ndarray) -> QuantumCircuit:
        """Constructs bound quantum circuit for sample x."""
        pass

    def get_circuit_metrics(self, sample_x: Optional[np.ndarray] = None) -> Dict[str, Any]:
        """Calculates circuit depth, gate counts, and 2-qubit operations."""
        sample = sample_x if sample_x is not None else np.zeros(self.num_qubits)
        qc = self.build_circuit(sample)
        ops = qc.count_ops()
        two_q_ops = sum(cnt for op, cnt in ops.items() if op in ("cx", "cz", "swap", "crz", "cp"))
        return {
            "num_qubits": self.num_qubits,
            "repetitions": self.repetitions,
            "entanglement": self.entanglement,
            "circuit_depth": qc.depth(),
            "total_gates": sum(ops.values()),
            "two_qubit_gates": two_q_ops,
            "gate_breakdown": dict(ops),
            "circuit_diagram": str(qc.draw(output="text")),
        }


class ZZFeatureMap(BaseQuantumFeatureMap):
    """
    Second-Order Pauli-Z Interaction Feature Map (ZZFeatureMap).
    
    Circuit Structure per Repetition:
      1. Layer of Hadamard gates H^⊗n
      2. Single-qubit phase rotations R_Z(2 * α * x_i)
      3. Entangling two-qubit ZZ phase gates for each edge (i, j):
         CNOT(i, j) -> R_Z(2 * α * (π - x_i)(π - x_j)) -> CNOT(i, j)
    """

    def __init__(
        self,
        num_qubits: int = 4,
        repetitions: int = 1,
        entanglement: str = "linear",
        alpha: float = 1.0,
        interaction_form: str = "havlicek",  # 'havlicek' ((pi-xi)(pi-xj)) or 'product' (xi*xj)
    ):
        super().__init__(
            num_qubits=num_qubits,
            repetitions=repetitions,
            entanglement=entanglement,
            alpha=alpha,
            name="zz_feature_map",
        )
        self.interaction_form = interaction_form.lower()

    def build_circuit(self, x: np.ndarray) -> QuantumCircuit:
        x_vec = self.validate_and_align_features(x)
        n = self.num_qubits
        qc = QuantumCircuit(n, name=self.name)
        pairs = self.get_entanglement_pairs()

        for _ in range(self.repetitions):
            # Superposition layer
            qc.h(range(n))

            # 1-local phase rotations
            for i in range(n):
                qc.rz(2.0 * self.alpha * x_vec[i], i)

            # 2-local ZZ entangling phase gates
            for i, j in pairs:
                if self.interaction_form == "havlicek":
                    phi_ij = 2.0 * (np.pi - x_vec[i]) * (np.pi - x_vec[j])
                else:
                    phi_ij = 2.0 * x_vec[i] * x_vec[j]

                qc.cx(i, j)
                qc.rz(self.alpha * phi_ij, j)
                qc.cx(i, j)

        return qc


class IQPFeatureMapWrapper(BaseQuantumFeatureMap):
    """
    Adapter wrapping Phase 05.1 IQPFeatureMap to ensure 100% architectural reuse.
    """

    def __init__(
        self,
        num_qubits: int = 4,
        repetitions: int = 1,
        entanglement: str = "linear",
        alpha: float = 1.0,
    ):
        super().__init__(
            num_qubits=num_qubits,
            repetitions=repetitions,
            entanglement=entanglement,
            alpha=alpha,
            name="iqp_feature_map",
        )
        self._inner_encoder = IQPFeatureMap(
            num_qubits=num_qubits,
            repetitions=repetitions,
            entanglement=entanglement,
            alpha=alpha,
        )

    def build_circuit(self, x: np.ndarray) -> QuantumCircuit:
        x_vec = self.validate_and_align_features(x)
        enc_res = self._inner_encoder.encode(x_vec)
        return enc_res.circuit


class PauliFeatureMap(BaseQuantumFeatureMap):
    """
    Configurable Pauli Feature Map.
    
    Supports arbitrary Pauli string combinations:
      - 'Z': R_Z rotations
      - 'X': R_X rotations
      - 'Y': R_Y rotations
      - 'ZZ': CNOT -> R_Z -> CNOT
      - 'XX': H -> CNOT -> R_Z -> CNOT -> H
    """

    def __init__(
        self,
        num_qubits: int = 4,
        repetitions: int = 1,
        entanglement: str = "linear",
        alpha: float = 1.0,
        pauli_strings: Optional[List[str]] = None,
    ):
        super().__init__(
            num_qubits=num_qubits,
            repetitions=repetitions,
            entanglement=entanglement,
            alpha=alpha,
            name="pauli_feature_map",
        )
        self.pauli_strings = [p.upper() for p in (pauli_strings or ["Z", "ZZ"])]

    def build_circuit(self, x: np.ndarray) -> QuantumCircuit:
        x_vec = self.validate_and_align_features(x)
        n = self.num_qubits
        qc = QuantumCircuit(n, name=self.name)
        pairs = self.get_entanglement_pairs()

        for _ in range(self.repetitions):
            qc.h(range(n))

            # 1-local operations
            for p in self.pauli_strings:
                if p == "Z":
                    for i in range(n):
                        qc.rz(2.0 * self.alpha * x_vec[i], i)
                elif p == "X":
                    for i in range(n):
                        qc.rx(2.0 * self.alpha * x_vec[i], i)
                elif p == "Y":
                    for i in range(n):
                        qc.ry(2.0 * self.alpha * x_vec[i], i)

            # 2-local operations
            for p in self.pauli_strings:
                if p == "ZZ":
                    for i, j in pairs:
                        qc.cx(i, j)
                        qc.rz(2.0 * self.alpha * x_vec[i] * x_vec[j], j)
                        qc.cx(i, j)
                elif p == "XX":
                    for i, j in pairs:
                        qc.h(i)
                        qc.h(j)
                        qc.cx(i, j)
                        qc.rz(2.0 * self.alpha * x_vec[i] * x_vec[j], j)
                        qc.cx(i, j)
                        qc.h(i)
                        qc.h(j)

        return qc


class CustomFeatureMap(BaseQuantumFeatureMap):
    """
    Custom Quantum Feature Map with User-Configurable Rotation and Entangling Gates.
    """

    def __init__(
        self,
        num_qubits: int = 4,
        repetitions: int = 1,
        entanglement: str = "linear",
        alpha: float = 1.0,
        rotations: Optional[List[str]] = None,
        two_qubit_gate: str = "cx",
    ):
        super().__init__(
            num_qubits=num_qubits,
            repetitions=repetitions,
            entanglement=entanglement,
            alpha=alpha,
            name="custom_feature_map",
        )
        self.rotations = [r.lower() for r in (rotations or ["ry", "rz"])]
        self.two_qubit_gate = two_qubit_gate.lower()

    def build_circuit(self, x: np.ndarray) -> QuantumCircuit:
        x_vec = self.validate_and_align_features(x)
        n = self.num_qubits
        qc = QuantumCircuit(n, name=self.name)
        pairs = self.get_entanglement_pairs()

        for _ in range(self.repetitions):
            for rot in self.rotations:
                for i in range(n):
                    if rot == "rx":
                        qc.rx(self.alpha * x_vec[i], i)
                    elif rot == "ry":
                        qc.ry(self.alpha * x_vec[i], i)
                    elif rot == "rz":
                        qc.rz(self.alpha * x_vec[i], i)

            for i, j in pairs:
                if self.two_qubit_gate == "cz":
                    qc.cz(i, j)
                else:
                    qc.cx(i, j)

        return qc


class FeatureMapFactory:
    """Factory creating configured quantum feature map instances."""

    @classmethod
    def create(cls, config: FeatureMapConfig) -> BaseQuantumFeatureMap:
        m_type = config.map_type.lower().strip()
        if m_type == "zz":
            return ZZFeatureMap(
                num_qubits=config.num_qubits,
                repetitions=config.repetitions,
                entanglement=config.entanglement,
                alpha=config.alpha,
            )
        elif m_type == "iqp":
            return IQPFeatureMapWrapper(
                num_qubits=config.num_qubits,
                repetitions=config.repetitions,
                entanglement=config.entanglement,
                alpha=config.alpha,
            )
        elif m_type == "pauli":
            return PauliFeatureMap(
                num_qubits=config.num_qubits,
                repetitions=config.repetitions,
                entanglement=config.entanglement,
                alpha=config.alpha,
                pauli_strings=config.pauli_strings,
            )
        elif m_type == "custom":
            return CustomFeatureMap(
                num_qubits=config.num_qubits,
                repetitions=config.repetitions,
                entanglement=config.entanglement,
                alpha=config.alpha,
            )
        else:
            return ZZFeatureMap(
                num_qubits=config.num_qubits,
                repetitions=config.repetitions,
                entanglement=config.entanglement,
                alpha=config.alpha,
            )
