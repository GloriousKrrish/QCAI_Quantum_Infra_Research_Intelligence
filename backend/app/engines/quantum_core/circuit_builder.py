"""
Quantum Circuit Builder.

Constructs parameterized and bound quantum circuits for:
1. QAOA (Quantum Approximate Optimization Algorithm):
   - Alternating Cost Hamiltonian Unitaries U(C, gamma) and Mixer Unitaries U(B, beta)
   - Arbitrary layer depth p
2. VQE (Variational Quantum Eigensolver):
   - RealAmplitudes, TwoLocal, and EfficientSU2 parameterized ansatz circuits
   - Configurable entanglement topologies (linear, full, circular)
   - Circuit metric extraction (depth, parameters, 2-qubit CX count)
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np

from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector
from qiskit.circuit.library import real_amplitudes, efficient_su2

from backend.app.engines.optimization.qubo.qubo_ising_converter import IsingModel
from .schemas import VQEAnsatzType


def extract_circuit_metrics(qc: QuantumCircuit) -> Dict[str, Any]:
    """
    Extracts structural complexity metrics from a Qiskit QuantumCircuit.
    """
    op_counts = dict(qc.count_ops())
    cx_count = op_counts.get("cx", 0) + op_counts.get("cnot", 0)
    rzz_count = op_counts.get("rzz", 0)

    return {
        "num_qubits": qc.num_qubits,
        "circuit_depth": qc.depth(),
        "num_parameters": qc.num_parameters,
        "total_gates": sum(op_counts.values()),
        "two_qubit_gates": cx_count + rzz_count,
        "gate_counts": op_counts,
    }


class QAOACircuitBuilder:
    """
    Generates depth-p QAOA quantum circuits for an IsingModel.
    """

    def __init__(self, ising_model: IsingModel, depth_p: int = 1):
        if depth_p < 1:
            raise ValueError(f"QAOA depth p must be >= 1, got {depth_p}")
        self.ising_model = ising_model
        self.depth_p = depth_p
        self.n_qubits = ising_model.num_spins

    def build_parameterized_circuit(self) -> Tuple[QuantumCircuit, ParameterVector, ParameterVector]:
        """
        Builds symbolic QAOA circuit with ParameterVectors for gammas and betas.
        Returns (qc, gammas, betas).
        """
        n = self.n_qubits
        p = self.depth_p

        gammas = ParameterVector("γ", p)
        betas = ParameterVector("β", p)

        qc = QuantumCircuit(n, name=f"QAOA_p{p}")

        # Uniform superposition initial state |+>^n
        for q in range(n):
            qc.h(q)

        # Alternating p layers
        for layer in range(p):
            gamma = gammas[layer]
            beta = betas[layer]

            # Cost Hamiltonian Unitary U(C, gamma) = exp(-i * gamma * H_C)
            # Quadratic ZZ interactions: exp(-i * gamma * J_ij * Z_i * Z_j)
            for (i, j), J_ij in self.ising_model.quadratic_terms.items():
                if abs(J_ij) > 1e-12:
                    # In Qiskit, RZZ(theta) = exp(-i * (theta/2) * Z Z), so theta = 2 * gamma * J_ij
                    qc.rzz(2.0 * float(J_ij) * gamma, i, j)

            # Linear Z fields: exp(-i * gamma * h_i * Z_i)
            for i, h_i in self.ising_model.linear_terms.items():
                if abs(h_i) > 1e-12:
                    # In Qiskit, RZ(theta) = exp(-i * (theta/2) * Z), so theta = 2 * gamma * h_i
                    qc.rz(2.0 * float(h_i) * gamma, i)

            # Mixer Hamiltonian Unitary U(B, beta) = exp(-i * beta * H_B)
            # In Qiskit, RX(theta) = exp(-i * (theta/2) * X), so theta = 2 * beta
            for q in range(n):
                qc.rx(2.0 * beta, q)

        return qc, gammas, betas

    def build_bound_circuit(
        self,
        gammas: Sequence[float],
        betas: Sequence[float],
        with_measurements: bool = True,
    ) -> QuantumCircuit:
        """
        Binds concrete numeric values for (gammas, betas) and optionally adds measurements.
        """
        if len(gammas) != self.depth_p or len(betas) != self.depth_p:
            raise ValueError(
                f"Parameter counts ({len(gammas)}, {len(betas)}) must equal depth p={self.depth_p}"
            )

        qc_param, param_g, param_b = self.build_parameterized_circuit()
        param_dict = {}
        for k in range(self.depth_p):
            param_dict[param_g[k]] = float(gammas[k])
            param_dict[param_b[k]] = float(betas[k])

        bound_qc = qc_param.assign_parameters(param_dict)

        if with_measurements:
            meas_qc = QuantumCircuit(self.n_qubits, self.n_qubits, name=f"QAOA_p{self.depth_p}_meas")
            meas_qc.compose(bound_qc, inplace=True)
            meas_qc.barrier()
            meas_qc.measure_all(add_bits=False)
            return meas_qc

        return bound_qc


class VQECircuitBuilder:
    """
    Generates variational quantum ansatz circuits for VQE.
    Supports RealAmplitudes, TwoLocal, and EfficientSU2 architectures.
    """

    def __init__(
        self,
        num_qubits: int,
        ansatz_type: VQEAnsatzType = VQEAnsatzType.REAL_AMPLITUDES,
        reps: int = 1,
        entanglement: str = "linear",
    ):
        if num_qubits < 1:
            raise ValueError(f"num_qubits must be >= 1, got {num_qubits}")
        if reps < 1:
            raise ValueError(f"reps must be >= 1, got {reps}")
        self.num_qubits = num_qubits
        self.ansatz_type = ansatz_type
        self.reps = reps
        self.entanglement = entanglement

    def build_parameterized_ansatz(self) -> QuantumCircuit:
        """
        Builds parameterized variational ansatz circuit.
        """
        n = self.num_qubits
        reps = self.reps
        ent = self.entanglement

        if self.ansatz_type == VQEAnsatzType.REAL_AMPLITUDES:
            # RY rotation layers with linear CX entangling ladders
            qc = real_amplitudes(n, reps=reps, entanglement=ent)
            qc.name = f"VQE_RealAmplitudes_r{reps}"
            return qc

        elif self.ansatz_type == VQEAnsatzType.EFFICIENT_SU2:
            # Hardware efficient RY + RZ rotation layers with CX entanglement
            qc = efficient_su2(n, reps=reps, entanglement=ent)
            qc.name = f"VQE_EfficientSU2_r{reps}"
            return qc

        elif self.ansatz_type == VQEAnsatzType.TWO_LOCAL:
            # Custom TwoLocal: RY rotations + CX entanglement
            qc = real_amplitudes(n, reps=reps, entanglement=ent)
            qc.name = f"VQE_TwoLocal_r{reps}"
            return qc

        else:
            raise ValueError(f"Unsupported VQE ansatz type: {self.ansatz_type}")

    def build_bound_circuit(
        self,
        parameters: Sequence[float],
        with_measurements: bool = True,
    ) -> QuantumCircuit:
        """
        Binds parameters to the ansatz and optionally appends measurements.
        """
        ansatz = self.build_parameterized_ansatz()
        if len(parameters) != ansatz.num_parameters:
            raise ValueError(
                f"Parameter vector length ({len(parameters)}) must match ansatz requirements ({ansatz.num_parameters})"
            )

        param_dict = {param: float(val) for param, val in zip(ansatz.parameters, parameters)}
        bound_qc = ansatz.assign_parameters(param_dict)

        if with_measurements:
            meas_qc = QuantumCircuit(self.num_qubits, self.num_qubits, name=f"{bound_qc.name}_meas")
            meas_qc.compose(bound_qc, inplace=True)
            meas_qc.barrier()
            meas_qc.measure_all(add_bits=False)
            return meas_qc

        return bound_qc

