"""
quantum_layers.py - Composable Quantum Layers for Hybrid Pipelines.

Wraps quantum feature encodings, variational circuit blocks, and observable measurements
into differentiable components with parameter freezing and parameter-shift gradients.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional, Tuple, Union
import numpy as np

from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector

from backend.app.engines.qml.encoding.angle_encoding import AngleEncoder
from backend.app.engines.qml.encoding.feature_maps import IQPFeatureMap
from backend.app.engines.qml.qnn.quantum_layers import (
    HardwareEfficientLayer,
    StronglyEntanglingLayer,
    SingleQubitNeuronLayer,
    MultiQubitNeuronLayer,
    QuantumLayerStack,
)
from backend.app.engines.qml.qnn.config import MeasurementConfig
from backend.app.engines.qml.qnn.measurement import MultiObservableMeasurementEngine
from .config import QuantumLayerConfig, QuantumComponentType


class HybridQuantumLayer:
    """
    Trainable quantum neural block inside a hybrid pipeline.
    
    Pipeline:
      Input vector x ──> [ Feature Encoding ] ──> [ Variational Layers U(θ) ] ──> [ Readout <O_k> ] ──> z
      
    Features:
      - Parameter freezing for Quantum Transfer Learning (self.trainable = False)
      - Exact Statevector and finite-shot Aer simulation modes
      - Analytical Parameter-Shift Rule gradient evaluation:
          ∂<O_k>/∂θ_j = ( <O_k>_(θ_j + π/2) - <O_k>_(θ_j - π/2) ) / 2
    """

    def __init__(self, config: Optional[QuantumLayerConfig] = None):
        self.config = config or QuantumLayerConfig()
        self.num_qubits = self.config.num_qubits
        self.trainable = self.config.trainable
        self.shots = self.config.shots

        # 1. Measurement Readout Engine
        meas_cfg = MeasurementConfig(observables=self.config.observables, shots=self.shots)
        self.measurement_engine = MultiObservableMeasurementEngine(
            num_qubits=self.num_qubits,
            config=meas_cfg,
        )
        self.num_outputs = self.measurement_engine.num_observables

        # 2. Variational Quantum Layer
        self._init_variational_block()

        # 3. Parameters
        self.theta = np.zeros(self.param_count, dtype=float)
        self._init_parameters()

        # Telemetry
        self.circuit_evaluations_count = 0

    def _init_variational_block(self) -> None:
        """Instantiates the underlying parameterized quantum circuit block."""
        l_type = self.config.layer_type.lower()
        n = self.num_qubits
        L = self.config.num_layers
        rot = self.config.rotation_gates
        ent = self.config.entanglement

        if l_type == "hardware_efficient":
            self.var_block = HardwareEfficientLayer(
                num_qubits=n, num_layers=L, rotation_gates=rot, entanglement=ent
            )
        elif l_type == "strongly_entangling":
            self.var_block = StronglyEntanglingLayer(num_qubits=n, num_layers=L)
        elif l_type == "single_qubit_neuron":
            self.var_block = SingleQubitNeuronLayer(num_qubits=n)
        elif l_type == "multi_qubit_neuron":
            self.var_block = MultiQubitNeuronLayer(num_qubits=n, entanglement=ent)
        else:
            self.var_block = HardwareEfficientLayer(
                num_qubits=n, num_layers=L, rotation_gates=["ry", "rz"], entanglement="linear"
            )

        self._param_count = self.var_block.num_parameters
        self.param_vector = self.var_block.parameter_vector

    def _init_parameters(self) -> None:
        """Initializes parameters with uniform values to prevent initial symmetry traps."""
        rng = np.random.RandomState(42)
        self.theta = rng.uniform(-0.1, 0.1, size=self.param_count)

    @property
    def param_count(self) -> int:
        return self._param_count

    def get_params(self) -> np.ndarray:
        return self.theta.copy()

    def set_params(self, params: np.ndarray) -> None:
        p = np.asarray(params, dtype=float)
        if len(p) != self.param_count:
            raise ValueError(f"Expected {self.param_count} parameters, got {len(p)}.")
        self.theta = p.copy()

    def freeze(self) -> None:
        """Freezes quantum parameters for transfer learning (zero gradient updates)."""
        self.trainable = False

    def unfreeze(self) -> None:
        """Unfreezes quantum parameters for end-to-end hybrid fine-tuning."""
        self.trainable = True

    def _encode_features(self, x: np.ndarray) -> QuantumCircuit:
        """Encodes classical input vector into quantum circuit state."""
        qc = QuantumCircuit(self.num_qubits, name="encoding")
        x_vec = np.asarray(x, dtype=float).ravel()

        # Pad or truncate gracefully with bounds check
        padded = np.zeros(self.num_qubits, dtype=float)
        copy_len = min(len(x_vec), self.num_qubits)
        padded[:copy_len] = x_vec[:copy_len]

        enc_type = self.config.encoding_type.lower()
        if enc_type == "angle":
            encoder = AngleEncoder(num_qubits=self.num_qubits, rotation="ry")
            enc_res = encoder.encode(padded)
            qc.compose(enc_res.circuit, inplace=True)
        elif enc_type == "iqp":
            encoder = IQPFeatureMap(num_qubits=self.num_qubits, repetitions=1)
            enc_res = encoder.encode(padded)
            qc.compose(enc_res.circuit, inplace=True)
        else:
            # Default RX encoding
            encoder = AngleEncoder(num_qubits=self.num_qubits, rotation="rx")
            enc_res = encoder.encode(padded)
            qc.compose(enc_res.circuit, inplace=True)

        return qc

    def build_sample_circuit(self, x: np.ndarray, theta: Optional[np.ndarray] = None) -> QuantumCircuit:
        """Synthesizes bound quantum circuit for input sample x and parameters theta."""
        active_theta = theta if theta is not None else self.theta
        qc = self._encode_features(x)

        # Bind parameters to variational circuit
        param_dict = {self.param_vector[i]: float(active_theta[i]) for i in range(self.param_count)}
        bound_var = self.var_block.circuit.assign_parameters(param_dict)
        qc.compose(bound_var, inplace=True)
        return qc

    def evaluate_sample(self, x: np.ndarray, theta: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Executes circuit on single sample x, returning expectation values <O_k> in [-1, +1].
        """
        qc = self.build_sample_circuit(x, theta)
        self.circuit_evaluations_count += 1
        return self.measurement_engine.evaluate_circuit(qc)

    def forward(self, X: np.ndarray, training: bool = True) -> np.ndarray:
        """
        Batch forward pass: maps input batch X into expectation vector matrix Z.
        Input shape: (N, in_features) -> Output shape: (N, num_outputs)
        """
        X_arr = np.asarray(X, dtype=float)
        if X_arr.ndim == 1:
            X_arr = X_arr.reshape(1, -1)

        N = len(X_arr)
        Z = np.zeros((N, self.num_outputs), dtype=float)
        for i in range(N):
            Z[i] = self.evaluate_sample(X_arr[i], self.theta)
        return Z

    def compute_parameter_shift_gradients(
        self,
        x: np.ndarray,
        grad_output: np.ndarray,
        theta: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """
        Computes analytical parameter-shift gradients:
          dL/dθ_j = sum_k (dL/d<O_k>) * ( <O_k>(θ_j + π/2) - <O_k>(θ_j - π/2) ) / 2
        """
        if not self.trainable:
            return np.zeros(self.param_count, dtype=float)

        active_theta = theta.copy() if theta is not None else self.theta.copy()
        shift = np.pi / 2.0
        grad_out = np.asarray(grad_output, dtype=float).ravel()

        param_grads = np.zeros(self.param_count, dtype=float)
        for j in range(self.param_count):
            # Plus shift: θ_j + π/2
            theta_plus = active_theta.copy()
            theta_plus[j] += shift
            exp_plus = self.evaluate_sample(x, theta_plus)

            # Minus shift: θ_j - π/2
            theta_minus = active_theta.copy()
            theta_minus[j] -= shift
            exp_minus = self.evaluate_sample(x, theta_minus)

            # Shift derivative d<O>/dθ_j
            d_exp_d_theta = (exp_plus - exp_minus) / 2.0
            param_grads[j] = float(np.sum(grad_out * d_exp_d_theta))

        return param_grads

    def compute_finite_difference_gradients(
        self,
        x: np.ndarray,
        grad_output: np.ndarray,
        theta: Optional[np.ndarray] = None,
        eps: float = 1e-5,
    ) -> np.ndarray:
        """
        Central finite difference gradient evaluation for scientific verification and fallback:
          dL/dθ_j = sum_k (dL/d<O_k>) * ( <O_k>(θ_j + ε) - <O_k>(θ_j - ε) ) / (2ε)
        """
        if not self.trainable:
            return np.zeros(self.param_count, dtype=float)

        active_theta = theta.copy() if theta is not None else self.theta.copy()
        grad_out = np.asarray(grad_output, dtype=float).ravel()

        param_grads = np.zeros(self.param_count, dtype=float)
        for j in range(self.param_count):
            th_plus = active_theta.copy()
            th_plus[j] += eps
            e_plus = self.evaluate_sample(x, th_plus)

            th_minus = active_theta.copy()
            th_minus[j] -= eps
            e_minus = self.evaluate_sample(x, th_minus)

            d_exp = (e_plus - e_minus) / (2.0 * eps)
            param_grads[j] = float(np.sum(grad_out * d_exp))

        return param_grads
