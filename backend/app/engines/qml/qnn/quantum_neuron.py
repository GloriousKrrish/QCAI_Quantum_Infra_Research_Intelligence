"""
quantum_neuron.py - Quantum Neuron Architectural Primitives.

Mathematical Foundation:
A classical artificial neuron computes:
    y = σ(w^T x + b)
where w^T x + b is an affine transformation in Euclidean space R^d, and σ is a
fixed non-linear activation (e.g., ReLU, Sigmoid).

In contrast, a Quantum Neuron operates in a complex Hilbert space H = C^(2^n):
1. Input Encoding: Maps classical feature vector x into a quantum state |ψ(x)>
   via parameterized unitary operations U_enc(x)|0>^⊗n.
2. Quantum Transformation: Applies parameterized unitary rotations U(θ)
   satisfying U^† U = I, preserving state normalization.
3. Entanglement: Entangling gates (e.g. CNOT, CZ) generate quantum superpositions
   and non-classical correlations across a 2^n dimensional state space.
4. Non-Linear Readout (Born Rule): Expectation values <O> = <ψ(x, θ)| O |ψ(x, θ)>
   exhibit intrinsic sinusoidal / trigonometric non-linearities without requiring
   an explicit classical non-linear activation function.
"""

from __future__ import annotations
from typing import List, Tuple, Dict, Any, Optional
import numpy as np

from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector, Parameter


class SingleQubitNeuron:
    """
    Single-Qubit Quantum Neuron.
    
    Architecture:
      |0> ── [Ry(x)] ── [Rz(θ_0)] ── [Ry(θ_1)] ── [Rz(θ_2)] ── (Measure <Z>)
      
    Mathematical Specification:
      Input encoding: |ψ_x> = Ry(x)|0> = cos(x/2)|0> + sin(x/2)|1>
      Trainable SU(2) Euler Unitary: U(θ) = Rz(θ_2) Ry(θ_1) Rz(θ_0)
      Output expectation: <Z> = <ψ(x, θ)| Z |ψ(x, θ)> ∈ [-1, +1]
      
    Parameters: 3 trainable parameters (θ_0, θ_1, θ_2).
    """

    def __init__(self, name: str = "q_neuron"):
        self.name = name
        self.num_qubits = 1
        self.num_parameters = 3
        self.param_vector = ParameterVector(f"{name}_θ", self.num_parameters)
        self.feature_param = Parameter(f"{name}_x")
        self.circuit = self._build_circuit()

    def _build_circuit(self) -> QuantumCircuit:
        qc = QuantumCircuit(1, name=self.name)
        # Input feature encoding
        qc.ry(self.feature_param, 0)
        # Universal SU(2) trainable Euler rotation
        qc.rz(self.param_vector[0], 0)
        qc.ry(self.param_vector[1], 0)
        qc.rz(self.param_vector[2], 0)
        return qc


class MultiQubitNeuron:
    """
    Multi-Qubit Quantum Neuron with Entangling Readout.
    
    Architecture:
      Qubit 0   ── [Ry(x_0)] ── [Ry(θ_0)] ──●─────────────
      Qubit 1   ── [Ry(x_1)] ── [Ry(θ_1)] ──┼────●────────
      ...                                    │    │
      Qubit n-1 ── [Ry(x_n-1)]─ [Ry(θ_n-1)]─X────X── (Measure <Z_readout>)
      
    Mathematical Specification:
      Input feature vector: x = [x_0, x_1, ..., x_{n-1}]^T ∈ R^n
      Separable initial state: |ψ_0> = ⊗_{i=0}^{n-1} [cos(x_i/2)|0> + sin(x_i/2)|1>]
      Trainable local rotations: U_rot(θ) = ⊗_{i=0}^{n-1} Ry(θ_i)
      Entangling topology: Controlled-NOT gates targeting readout qubit n-1:
        |ψ_final> = (∏_{i=0}^{n-2} CNOT(i -> n-1)) U_rot(θ) |ψ_0>
      Output expectation: <Z_{n-1}> = <ψ_final| Z_{n-1} |ψ_final> ∈ [-1, +1]
      
    Hilbert Space Dimensionality: 2^n complex dimensions.
    Trainable parameters: n parameters (θ_0, ..., θ_{n-1}).
    """

    def __init__(self, num_qubits: int = 4, name: str = "mq_neuron"):
        if num_qubits < 2:
            raise ValueError("MultiQubitNeuron requires at least 2 qubits.")
        self.num_qubits = num_qubits
        self.name = name
        self.num_parameters = num_qubits
        self.param_vector = ParameterVector(f"{name}_θ", self.num_parameters)
        self.feature_vector = ParameterVector(f"{name}_x", num_qubits)
        self.circuit = self._build_circuit()

    def _build_circuit(self) -> QuantumCircuit:
        n = self.num_qubits
        qc = QuantumCircuit(n, name=self.name)
        # Feature encoding
        for i in range(n):
            qc.ry(self.feature_vector[i], i)
        # Trainable rotations
        for i in range(n):
            qc.ry(self.param_vector[i], i)
        # Multi-qubit entangling cascade into readout qubit (n-1)
        readout_qubit = n - 1
        for i in range(n - 1):
            qc.cx(i, readout_qubit)
        return qc

