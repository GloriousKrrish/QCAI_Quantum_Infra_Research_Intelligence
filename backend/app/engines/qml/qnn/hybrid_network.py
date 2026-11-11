"""
hybrid_network.py - Hybrid Quantum-Classical Neural Network Architecture.

Pipeline:
  Input Features (x ∈ R^d)
         ↓
  [Optional Classical Pre-Layer: x' = W_pre x + b_pre]
         ↓
  Quantum Data Encoding (U_enc(x'))
         ↓
  Trainable Quantum Layers Stack (U(θ))
         ↓
  Multi-Observable Quantum Readout: z = [<O_1>, ..., <O_K>]^T ∈ [-1, +1]^K
         ↓
  Classical Post-Processing Dense Layer: h = W_post z + b_post
         ↓
  Task Activation:
    - Binary Classification:   y_hat = σ(h) ∈ [0, 1]
    - Multiclass Classification: y_hat = Softmax(h) ∈ Δ^(C-1)
    - Continuous Regression:   y_hat = h ∈ R
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector

from backend.app.engines.qml.encoding import EncodingRegistry
from .config import HybridArchitectureConfig, QuantumLayerConfig
from .quantum_layers import QuantumLayerStack
from .measurement import MultiObservableMeasurementEngine


class HybridQNNNetwork:
    """
    Hybrid Quantum-Classical Neural Network Model.
    """

    def __init__(self, config: Optional[HybridArchitectureConfig] = None):
        self.config = config or HybridArchitectureConfig()
        self.task_type = self.config.task_type
        self.num_qubits = self.config.num_qubits
        self.input_dim = self.config.input_dim
        self.num_classes = self.config.num_classes if self.task_type == "multiclass_classification" else 1

        # 1. Quantum Layer Stack
        self.quantum_stack = QuantumLayerStack(
            num_qubits=self.num_qubits,
            layer_configs=self.config.quantum_layers,
            name="qnn_stack",
        )
        self.quantum_param_count = self.quantum_stack.total_parameters

        # Flattened list of Qiskit Parameter objects in the quantum layers
        self._q_circuit, self._q_param_vectors = self.quantum_stack.assemble_circuit()
        self._all_q_params = [p for pvec in self._q_param_vectors for p in pvec]

        # 2. Multi-Observable Measurement Engine
        self.measurement_engine = MultiObservableMeasurementEngine(
            num_qubits=self.num_qubits,
            observables=self.config.observables,
            config=None,
        )
        self.measurement_dim = self.measurement_engine.num_observables

        # 3. Classical Post-Processing Dimensions
        # Input to classical post-processing: expectation vector z of size K
        self.use_post = self.config.use_classical_post
        self.post_hidden_dim = self.config.post_hidden_dim
        self.output_dim = self.num_classes

        # 4. Weights storage
        self.quantum_params = np.zeros(self.quantum_param_count, dtype=float)
        self.W_post: np.ndarray = np.empty((0, 0))
        self.b_post: np.ndarray = np.empty((0,))

        self._init_parameters(self.config.seed or 42)

    def _init_parameters(self, seed: int = 42) -> None:
        """Initializes quantum rotation parameters and classical weights/biases."""
        rng = np.random.RandomState(seed)

        # Quantum parameters: Uniform random in [-π, π]
        self.quantum_params = rng.uniform(-np.pi, np.pi, size=self.quantum_param_count)

        if self.use_post:
            K = self.measurement_dim
            out_d = self.output_dim
            # Xavier/Glorot initialization for classical dense layer
            limit = np.sqrt(6.0 / (K + out_d))
            self.W_post = rng.uniform(-limit, limit, size=(out_d, K))
            self.b_post = np.zeros(out_d, dtype=float)
        else:
            self.W_post = np.eye(self.output_dim, self.measurement_dim)
            self.b_post = np.zeros(self.output_dim, dtype=float)

    @property
    def total_param_count(self) -> int:
        classical_count = self.W_post.size + self.b_post.size
        return self.quantum_param_count + classical_count

    def get_flat_parameters(self) -> np.ndarray:
        """Serializes all model parameters into a single 1D numpy array."""
        parts = [self.quantum_params]
        if self.use_post:
            parts.extend([self.W_post.ravel(), self.b_post.ravel()])
        return np.concatenate(parts)

    def set_flat_parameters(self, flat_params: np.ndarray) -> None:
        """Unpacks a 1D numpy array into quantum parameters and classical weights."""
        qp_len = self.quantum_param_count
        self.quantum_params = np.array(flat_params[:qp_len], dtype=float)

        if self.use_post:
            idx = qp_len
            w_size = self.W_post.size
            self.W_post = np.array(flat_params[idx : idx + w_size]).reshape(self.W_post.shape)
            idx += w_size
            b_size = self.b_post.size
            self.b_post = np.array(flat_params[idx : idx + b_size]).reshape(self.b_post.shape)

    def build_sample_circuit(self, x: np.ndarray) -> QuantumCircuit:
        """
        Builds complete bound quantum circuit for a single sample x.
        Applies encoding followed by quantum layers assigned with current quantum parameters.
        """
        # 1. Encode x
        # Ensure x length matches num_qubits (truncate or zero-pad if necessary)
        x_adj = np.zeros(self.num_qubits, dtype=float)
        limit = min(len(x), self.num_qubits)
        x_adj[:limit] = x[:limit]

        encoder = EncodingRegistry.get_encoder(self.config.encoding_type, num_qubits=self.num_qubits)
        enc_res = encoder.encode(x_adj)
        qc = enc_res.circuit.copy()

        # 2. Append unassigned quantum layers
        assembled_q_circuit, _ = self.quantum_stack.assemble_circuit()
        qc.compose(assembled_q_circuit, inplace=True)

        # 3. Assign quantum parameters
        bind_dict = {
            self._all_q_params[i]: float(self.quantum_params[i])
            for i in range(self.quantum_param_count)
        }
        return qc.assign_parameters(bind_dict)

    def forward_single(
        self,
        x: np.ndarray,
        return_intermediates: bool = False,
    ) -> Tuple[np.ndarray, Optional[Dict[str, Any]]]:
        """
        Executes hybrid forward pass for a single input vector x.
        
        Returns:
          y_hat: prediction output (scalar or probability vector)
          intermediates: optional dictionary containing z, h, and circuit
        """
        # 1. Quantum Circuit Execution
        bound_qc = self.build_sample_circuit(x)
        z = self.measurement_engine.evaluate_circuit(bound_qc, shots_override=self.config.shots)

        # 2. Classical Post-Processing: h = W_post * z + b_post
        if self.use_post:
            h = np.dot(self.W_post, z) + self.b_post
        else:
            h = z[: self.output_dim]

        # 3. Task Activation
        if self.task_type == "binary_classification":
            # Sigmoid activation: σ(h) = 1 / (1 + exp(-h))
            logit = float(h[0]) if hasattr(h, "__len__") else float(h)
            clipped_logit = max(-50.0, min(50.0, logit))
            prob_1 = 1.0 / (1.0 + np.exp(-clipped_logit))
            y_hat = np.array([1.0 - prob_1, prob_1], dtype=float)

        elif self.task_type == "multiclass_classification":
            # Softmax activation: exp(h_c - max(h)) / sum(exp(h_j - max(h)))
            shifted_h = h - np.max(h)
            exp_h = np.exp(shifted_h)
            y_hat = exp_h / np.sum(exp_h)

        elif self.task_type == "regression":
            # Linear / Identity activation
            y_hat = np.array(h, dtype=float)

        else:
            y_hat = np.array(h, dtype=float)

        intermediates = None
        if return_intermediates:
            intermediates = {
                "bound_circuit": bound_qc,
                "z": z,
                "h": h,
                "y_hat": y_hat,
            }

        return y_hat, intermediates

    def forward_batch(self, X: np.ndarray) -> np.ndarray:
        """Executes forward pass over batch of inputs X of shape (N, d)."""
        outputs = []
        for i in range(len(X)):
            y_hat, _ = self.forward_single(X[i], return_intermediates=False)
            outputs.append(y_hat)
        return np.array(outputs)

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Returns hard discrete labels for classification or continuous values for regression.
        """
        raw_outputs = self.forward_batch(X)
        if self.task_type == "binary_classification":
            # raw_outputs shape (N, 2): [P(0), P(1)]
            prob_1 = raw_outputs[:, 1]
            return (prob_1 >= 0.5).astype(int)
        elif self.task_type == "multiclass_classification":
            # raw_outputs shape (N, C): argmax
            return np.argmax(raw_outputs, axis=1)
        elif self.task_type == "regression":
            # raw_outputs shape (N, 1) or (N,)
            return raw_outputs.squeeze()
        return raw_outputs

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Returns calibrated probability distributions for classification tasks."""
        if self.task_type == "regression":
            raise ValueError("predict_proba is not supported for regression tasks.")
        return self.forward_batch(X)

