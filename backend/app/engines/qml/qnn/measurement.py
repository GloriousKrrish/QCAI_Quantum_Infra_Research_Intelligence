"""
measurement.py - Multi-Observable Measurement & Quantum Readout Engine.

Mathematical Formulation:
In quantum mechanics, the expectation value of a Hermitian observable O
for a state |ψ> is given by:
    <O> = <ψ| O |ψ> ∈ [λ_min, λ_max]

For Pauli observables O ∈ {X, Y, Z}^⊗n:
    Eigenvalues λ ∈ {-1, +1}
    Expectation value <O> ∈ [-1, +1]

Endianness in Qiskit:
Qiskit employs little-endian bit and qubit ordering:
  - Qubit 0 is the rightmost character in a Pauli string:
      Z_0 on 4 qubits  -> 'IIIZ'
      Z_1 on 4 qubits  -> 'IIZI'
      X_2 on 4 qubits  -> 'IXII'
      Y_3 on 4 qubits  -> 'YIII'
      Z_0 Z_1 on 4 q   -> 'IIZZ'
      Z_0 X_1 on 4 q   -> 'IIXZ'

Finite-Shot Eigenbasis Measurement:
Computational basis measurement projects onto the Z eigenbasis {|0>, |1>}.
To sample arbitrary Pauli strings in finite-shot simulation:
  - Z observable: Measure directly in computational basis.
  - X observable: Apply Hadamard H before measurement: H|±> = |0/1>.
  - Y observable: Apply S^† H before measurement: S^† H|±i> = |0/1>.
The eigenvalue corresponding to bitstring b is (-1)^count(active 1-bits).
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional, Tuple, Union
import re
import numpy as np

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, SparsePauliOp
from qiskit_aer import AerSimulator

from .config import MeasurementConfig


def parse_observable_string(obs_name: str, num_qubits: int) -> Tuple[SparsePauliOp, str]:
    """
    Parses human-readable observable name into a Qiskit SparsePauliOp.
    
    Supported formats:
      - 'Z0', 'X1', 'Y2' (single qubit observable)
      - 'Z0Z1', 'X0X1', 'Z0X1' (composite tensor observables)
      - 'ZZII', 'IIIZ' (direct Pauli string of length num_qubits, little-endian)
      - 'parity_z' (Z on all qubits: 'ZZ...Z')
      
    Returns:
      (SparsePauliOp, canonical_pauli_string)
    """
    clean_obs = obs_name.strip()
    n = num_qubits

    # 1. Parity observable
    if clean_obs.lower() == "parity_z":
        p_str = "Z" * n
        return SparsePauliOp(p_str), p_str

    # 2. Direct Pauli string (e.g., 'IIIZ', 'IIZZ')
    if len(clean_obs) == n and all(c in "IXYZixyz" for c in clean_obs):
        p_str = clean_obs.upper()
        return SparsePauliOp(p_str), p_str

    # 3. Indexed tokens e.g. 'Z0', 'X1', 'Z0Z1', 'Z0X1'
    tokens = re.findall(r"([XYZxyz])(\d+)", clean_obs)
    if tokens:
        pauli_chars = ["I"] * n
        for pauli, q_str in tokens:
            q_idx = int(q_str)
            if q_idx >= n:
                raise ValueError(
                    f"Observable '{clean_obs}' references qubit index {q_idx}, "
                    f"but system has only {n} qubits (0 to {n-1})."
                )
            # In Qiskit little-endian: qubit q_idx is at char index (n - 1 - q_idx)
            pauli_chars[n - 1 - q_idx] = pauli.upper()
        p_str = "".join(pauli_chars)
        return SparsePauliOp(p_str), p_str

    raise ValueError(
        f"Unrecognized observable format: '{obs_name}'. "
        f"Valid formats include 'Z0', 'X1', 'Y2', 'Z0Z1', 'IIIZ', or 'parity_z'."
    )


class MultiObservableMeasurementEngine:
    """
    Multi-Observable Measurement and Expectation Engine.
    
    Transforms a quantum circuit state |ψ> into a feature vector of expectation values:
      z = [<O_1>, <O_2>, ..., <O_K>]^T ∈ [-1, +1]^K
    """

    def __init__(
        self,
        num_qubits: int,
        config: Optional[MeasurementConfig] = None,
        observables: Optional[List[str]] = None,
    ):
        self.num_qubits = num_qubits
        self.config = config or MeasurementConfig()
        obs_names = observables or self.config.observables or ["Z0"]
        self.observable_names = obs_names
        self.shots = self.config.shots
        self.seed = self.config.seed

        self.parsed_observables: List[Tuple[str, SparsePauliOp, str]] = []
        for name in obs_names:
            op, canonical_str = parse_observable_string(name, self.num_qubits)
            self.parsed_observables.append((name, op, canonical_str))

    @property
    def num_observables(self) -> int:
        return len(self.parsed_observables)

    @property
    def canonical_pauli_strings(self) -> List[str]:
        return [item[2] for item in self.parsed_observables]

    def evaluate_circuit(
        self,
        circuit: QuantumCircuit,
        shots_override: Optional[int] = None,
    ) -> np.ndarray:
        """
        Computes expectation values for all configured observables.
        Returns array of shape (K,) with expectation values in [-1, +1].
        """
        active_shots = shots_override if shots_override is not None else self.shots

        if active_shots is None or active_shots <= 0:
            # Mode 1: Exact Statevector expectation
            sv = Statevector(circuit)
            results = np.zeros(len(self.parsed_observables), dtype=float)
            for idx, (_, op, _) in enumerate(self.parsed_observables):
                val = float(sv.expectation_value(op).real)
                results[idx] = max(-1.0, min(1.0, val))
            return results
        else:
            # Mode 2: Finite shot measurement on AerSimulator with basis rotation
            return self._evaluate_with_shots(circuit, active_shots)

    def _evaluate_with_shots(self, circuit: QuantumCircuit, shots: int) -> np.ndarray:
        """Executes basis-rotated circuits on AerSimulator for finite shot statistics."""
        results = np.zeros(len(self.parsed_observables), dtype=float)
        backend = AerSimulator(seed_simulator=self.seed)

        for idx, (name, _, pauli_str) in enumerate(self.parsed_observables):
            meas_qc = circuit.copy()
            # In little-endian pauli_str of length n: char at index (n - 1 - q) is for qubit q
            active_qubits = []
            for q in range(self.num_qubits):
                char = pauli_str[self.num_qubits - 1 - q]
                if char == "X":
                    meas_qc.h(q)
                    active_qubits.append(q)
                elif char == "Y":
                    meas_qc.sdg(q)
                    meas_qc.h(q)
                    active_qubits.append(q)
                elif char == "Z":
                    active_qubits.append(q)

            meas_qc.measure_all()
            res = backend.run(meas_qc, shots=shots).result()
            counts = res.get_counts()

            # For each bitstring, eigenvalue is (-1)^(sum of bits at active_qubits)
            weighted_val = 0.0
            for bstr, count in counts.items():
                # In Qiskit bitstring 'b_{n-1}...b_0', qubit q is at char index -(q + 1)
                parity = sum(int(bstr[-(q + 1)]) for q in active_qubits) % 2
                eigenval = -1.0 if parity == 1 else 1.0
                weighted_val += eigenval * count

            val = float(weighted_val / shots)
            results[idx] = max(-1.0, min(1.0, val))

        return results

    def compare_statevector_vs_shots(
        self,
        circuit: QuantumCircuit,
        shot_levels: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """
        Scientifically validates shot convergence against exact statevector.
        Returns discrepancy metrics for each shot level.
        """
        shots_to_test = shot_levels or [200, 1000, 8192]
        exact_exp = self.evaluate_circuit(circuit, shots_override=None)

        comparison_data = []
        for s in shots_to_test:
            shot_exp = self.evaluate_circuit(circuit, shots_override=s)
            diff = np.abs(shot_exp - exact_exp)
            comparison_data.append({
                "shots": s,
                "exact_expectations": [float(v) for v in exact_exp],
                "shot_expectations": [float(v) for v in shot_exp],
                "max_discrepancy": float(np.max(diff)),
                "mean_discrepancy": float(np.mean(diff)),
            })

        return {
            "num_qubits": self.num_qubits,
            "observables": self.observable_names,
            "canonical_pauli_strings": self.canonical_pauli_strings,
            "convergence_results": comparison_data,
        }

