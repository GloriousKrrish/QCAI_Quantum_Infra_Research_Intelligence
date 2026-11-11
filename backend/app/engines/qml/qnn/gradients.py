"""
gradients.py - Analytical Parameter-Shift Rule & Hybrid Backpropagation Engine.

Mathematical Formulation:
Let the hybrid quantum-classical loss be:
    L(θ, W_post, b_post) = Loss(y, y_hat)
where:
    y_hat = Activation(h)
    h = W_post z(x, θ) + b_post
    z_k(x, θ) = <O_k>_θ = <0| U_enc^†(x) U^†(θ) O_k U(θ) U_enc(x) |0>

1. Classical Pre-activation Gradient:
   Let δ = ∂L / ∂h ∈ R^d_out (computed via loss_functions.py).

2. Classical Post-Processing Gradients:
   ∂L / ∂W_post = δ z^T ∈ R^(d_out × K)
   ∂L / ∂b_post = δ     ∈ R^d_out

3. Quantum Backpropagated Gradient:
   ∂L / ∂z = W_post^T δ ∈ R^K

4. Quantum Parameter-Shift Rule:
   For rotation generator G with eigenvalues ±1/2:
     ∂z_k / ∂θ_j = [ <O_k>(θ_j + π/2) - <O_k>(θ_j - π/2) ] / 2
     
   By the chain rule:
     ∂L / ∂θ_j = sum_{k=1}^K (∂L / ∂z_k) * (∂z_k / ∂θ_j)
               = (∂L / ∂z) · (∂z / ∂θ_j)
"""

from __future__ import annotations
from typing import Dict, Any, Tuple, Optional, List
import numpy as np

from qiskit import QuantumCircuit
from backend.app.engines.qml.encoding import EncodingRegistry
from .hybrid_network import HybridQNNNetwork
from .loss_functions import BaseLossFunction


class QNNGradientEngine:
    """
    Computes hybrid quantum-classical gradients via Parameter-Shift Rule & Backprop.
    """

    SHIFT = np.pi / 2.0
    FD_EPSILON = 1e-5

    @classmethod
    def compute_hybrid_gradient(
        cls,
        network: HybridQNNNetwork,
        X: np.ndarray,
        y: np.ndarray,
        loss_fn: BaseLossFunction,
    ) -> Tuple[float, np.ndarray]:
        """
        Computes analytical loss and gradient vector dL/dΦ for full parameter vector Φ.
        Evaluates exact parameter-shift rule on quantum layers and backprop on classical layers.
        
        Returns:
          (loss, flat_gradient_vector)
        """
        N = len(X)
        if N == 0:
            return 0.0, np.zeros(network.total_param_count, dtype=float)

        P_q = network.quantum_param_count
        K = network.measurement_dim
        out_dim = network.output_dim
        shift = cls.SHIFT

        # Forward pass over batch to collect outputs and intermediate expectation vectors
        z_batch = []
        y_hat_batch = []

        for i in range(N):
            y_hat_i, inter_i = network.forward_single(X[i], return_intermediates=True)
            z_batch.append(inter_i["z"])
            y_hat_batch.append(y_hat_i)

        z_mat = np.array(z_batch)  # (N, K)
        y_hat_mat = np.array(y_hat_batch)  # (N, out_dim) or (N, 2)

        # Compute loss and pre-activation gradient delta = dL / dh
        loss, delta_mat = loss_fn.compute_loss_and_grad_wrt_logits(y, y_hat_mat)  # (N, out_dim)

        # Classical gradients accumulation
        if network.use_post:
            # dL / dW_post = sum_i delta_i z_i^T
            grad_W = np.dot(delta_mat.T, z_mat)  # (out_dim, K)
            # dL / db_post = sum_i delta_i
            grad_b = np.sum(delta_mat, axis=0)  # (out_dim,)
            # Backpropagated delta to quantum observables: delta_z = delta * W_post
            delta_z_mat = np.dot(delta_mat, network.W_post)  # (N, K)
        else:
            grad_W = np.zeros((0, 0))
            grad_b = np.zeros(0)
            delta_z_mat = delta_mat[:, :K]

        # Quantum gradients via Parameter-Shift Rule
        grad_theta = np.zeros(P_q, dtype=float)
        all_q_params = network._all_q_params
        curr_q_params = network.quantum_params.copy()
        encoder = EncodingRegistry.get_encoder(network.config.encoding_type, num_qubits=network.num_qubits)

        for j in range(P_q):
            # Parameter θ_j + π/2
            params_plus = curr_q_params.copy()
            params_plus[j] += shift
            bind_plus = {all_q_params[i]: float(params_plus[i]) for i in range(P_q)}
            assembled_qc_plus = network._q_circuit.assign_parameters(bind_plus)

            # Parameter θ_j - π/2
            params_minus = curr_q_params.copy()
            params_minus[j] -= shift
            bind_minus = {all_q_params[i]: float(params_minus[i]) for i in range(P_q)}
            assembled_qc_minus = network._q_circuit.assign_parameters(bind_minus)

            # Evaluate shifted states across batch
            # For efficiency and exactness:
            # dz_k / dθ_j = ( <O_k>+ - <O_k>- ) / 2
            # dL / dθ_j = sum_i (delta_z_i · dz_i / dθ_j)
            for i in range(N):
                # Sample input circuit
                x_i = X[i]
                x_adj = np.zeros(network.num_qubits, dtype=float)
                lim = min(len(x_i), network.num_qubits)
                x_adj[:lim] = x_i[:lim]

                qc_sample_plus = encoder.encode(x_adj).circuit.copy()
                qc_sample_plus.compose(assembled_qc_plus, inplace=True)
                z_plus = network.measurement_engine.evaluate_circuit(qc_sample_plus)

                qc_sample_minus = encoder.encode(x_adj).circuit.copy()
                qc_sample_minus.compose(assembled_qc_minus, inplace=True)
                z_minus = network.measurement_engine.evaluate_circuit(qc_sample_minus)

                dz_j = (z_plus - z_minus) / 2.0
                grad_theta[j] += np.dot(delta_z_mat[i], dz_j)

        # Assemble full flat gradient
        if network.use_post:
            flat_grad = np.concatenate([grad_theta, grad_W.ravel(), grad_b.ravel()])
        else:
            flat_grad = grad_theta

        return float(loss), flat_grad

    @classmethod
    def compute_finite_difference_gradient(
        cls,
        network: HybridQNNNetwork,
        X: np.ndarray,
        y: np.ndarray,
        loss_fn: BaseLossFunction,
        epsilon: float = 1e-5,
    ) -> Tuple[float, np.ndarray]:
        """
        Computes numerical two-sided central finite-difference gradient:
          dL/dΦ_i ≈ [ L(Φ + ε e_i) - L(Φ - ε e_i) ] / (2 ε)
        """
        original_params = network.get_flat_parameters().copy()
        P = len(original_params)
        fd_grad = np.zeros(P, dtype=float)

        # Base loss
        y_pred_base = network.forward_batch(X)
        base_loss = loss_fn(y, y_pred_base)

        for i in range(P):
            # Forward perturbation
            p_plus = original_params.copy()
            p_plus[i] += epsilon
            network.set_flat_parameters(p_plus)
            y_pred_plus = network.forward_batch(X)
            loss_plus = loss_fn(y, y_pred_plus)

            # Backward perturbation
            p_minus = original_params.copy()
            p_minus[i] -= epsilon
            network.set_flat_parameters(p_minus)
            y_pred_minus = network.forward_batch(X)
            loss_minus = loss_fn(y, y_pred_minus)

            fd_grad[i] = (loss_plus - loss_minus) / (2.0 * epsilon)

        network.set_flat_parameters(original_params)
        return float(base_loss), fd_grad

    @classmethod
    def validate_gradients(
        cls,
        network: HybridQNNNetwork,
        X: np.ndarray,
        y: np.ndarray,
        loss_fn: BaseLossFunction,
        epsilon: float = 1e-5,
    ) -> Dict[str, Any]:
        """
        Scientifically validates analytical hybrid gradients against finite differences.
        """
        loss_ana, grad_ana = cls.compute_hybrid_gradient(network, X, y, loss_fn)
        _, grad_fd = cls.compute_finite_difference_gradient(network, X, y, loss_fn, epsilon=epsilon)

        abs_diff = np.abs(grad_ana - grad_fd)
        denom = np.maximum(np.abs(grad_ana) + np.abs(grad_fd), 1e-8)
        rel_diff = abs_diff / denom

        return {
            "loss": float(loss_ana),
            "max_discrepancy": float(np.max(abs_diff)),
            "mean_discrepancy": float(np.mean(abs_diff)),
            "median_discrepancy": float(np.median(abs_diff)),
            "max_relative_discrepancy": float(np.max(rel_diff)),
            "analytical_gradient": [float(v) for v in grad_ana],
            "finite_difference_gradient": [float(v) for v in grad_fd],
            "is_valid": bool(np.max(abs_diff) < 1e-4),
        }

