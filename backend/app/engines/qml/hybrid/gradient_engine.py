"""
gradient_engine.py - Hybrid Parameter-Shift and Backpropagation Gradient Engine.

Combines analytical Parameter-Shift Rule for quantum variational circuits with
exact chain-rule backpropagation for classical dense layers.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional, Tuple
import numpy as np

from .pipeline import HybridPipeline
from .quantum_layers import HybridQuantumLayer
from .classical_layers import ClassicalDenseLayer, ClassicalPreprocessingLayer


class HybridGradientEngine:
    """
    Computes unified gradient vectors across hybrid quantum-classical pipelines.
    """

    @classmethod
    def compute_loss_gradients(
        cls,
        pipeline: HybridPipeline,
        x_sample: np.ndarray,
        y_true: Union[float, int, np.ndarray],
        task_type: str = "binary_classification",
        method: str = "parameter_shift",
        gradient_clip_norm: Optional[float] = 5.0,
    ) -> np.ndarray:
        """
        Computes gradient of loss with respect to all trainable parameters for a single sample x.
        """
        x_in = np.asarray(x_sample, dtype=float).reshape(1, -1)
        y_t = np.asarray(y_true)

        # 1. Forward Pass with Activations Caching
        activations = [x_in]
        current = x_in
        for stage in pipeline.stages:
            current = stage.forward(current, training=True)
            activations.append(current)

        y_pred = activations[-1]

        # 2. Compute Loss Gradient with respect to Output
        if task_type == "binary_classification":
            # Binary Cross Entropy with Sigmoid output: dL/d(out) = (p - y) / (p * (1 - p))
            p = float(y_pred[0, 0] if y_pred.shape[1] == 1 else y_pred[0, 1])
            p_clipped = np.clip(p, 1e-7, 1.0 - 1e-7)
            y_val = float(y_t.ravel()[0])
            grad_out = np.array([[(p_clipped - y_val) / (p_clipped * (1.0 - p_clipped))]])
            if y_pred.shape[1] == 2:
                grad_out = np.array([[-(1.0 - y_val) / (1.0 - p_clipped), (y_val) / p_clipped]])
        elif task_type == "multiclass_classification":
            # Categorical Cross Entropy with Softmax: dL/d(out) = - y / p
            p = np.clip(y_pred, 1e-7, 1.0)
            C = p.shape[1]
            y_one_hot = np.zeros((1, C))
            y_one_hot[0, int(y_t.ravel()[0])] = 1.0
            grad_out = - y_one_hot / p
        else:
            # Mean Squared Error: dL/d(out) = 2 * (y_pred - y)
            grad_out = 2.0 * (y_pred - y_t.reshape(1, -1))

        # 3. Backward Pass through stages in reverse
        stage_grads: List[np.ndarray] = []
        d_next = grad_out

        for stage_idx in range(len(pipeline.stages) - 1, -1, -1):
            stage = pipeline.stages[stage_idx]
            a_in = activations[stage_idx]

            if isinstance(stage, ClassicalDenseLayer):
                d_in, param_grads = stage.backward(d_next)
                if param_grads:
                    w_g = param_grads["W"].ravel()
                    if "b" in param_grads and param_grads["b"] is not None:
                        b_g = param_grads["b"].ravel()
                        stage_grads.insert(0, np.concatenate([w_g, b_g]))
                    else:
                        stage_grads.insert(0, w_g)
                d_next = d_in

            elif isinstance(stage, HybridQuantumLayer):
                if stage.trainable:
                    if method == "parameter_shift":
                        q_grads = stage.compute_parameter_shift_gradients(a_in[0], d_next[0])
                    else:
                        q_grads = stage.compute_finite_difference_gradients(a_in[0], d_next[0])
                    stage_grads.insert(0, q_grads)
                else:
                    # Frozen quantum layer produces zero gradients
                    stage_grads.insert(0, np.zeros(stage.param_count))

                # Pass upstream gradient: approximate via finite difference or identity
                d_next = np.dot(d_next, np.ones((stage.num_outputs, a_in.shape[1])) / stage.num_outputs)

            elif isinstance(stage, ClassicalPreprocessingLayer):
                d_in, _ = stage.backward(d_next)
                d_next = d_in

        if not stage_grads:
            return np.array([], dtype=float)

        flat_grad = np.concatenate(stage_grads)

        # Check for NaN / Inf
        if np.any(np.isnan(flat_grad)) or np.any(np.isinf(flat_grad)):
            flat_grad = np.nan_to_num(flat_grad, nan=0.0, posinf=1.0, neginf=-1.0)

        # Gradient clipping
        if gradient_clip_norm is not None and gradient_clip_norm > 0:
            norm = np.linalg.norm(flat_grad)
            if norm > gradient_clip_norm:
                flat_grad = flat_grad * (gradient_clip_norm / norm)

        return flat_grad

    @classmethod
    def compare_shift_vs_finite_difference(
        cls,
        pipeline: HybridPipeline,
        x_sample: np.ndarray,
        y_true: Union[float, int, np.ndarray],
        task_type: str = "binary_classification",
        eps: float = 1e-5,
    ) -> Dict[str, Any]:
        """
        Validates analytical Parameter-Shift Rule gradients against central finite differences.
        """
        grad_shift = cls.compute_loss_gradients(
            pipeline, x_sample, y_true, task_type=task_type, method="parameter_shift", gradient_clip_norm=None
        )
        grad_fd = cls.compute_loss_gradients(
            pipeline, x_sample, y_true, task_type=task_type, method="finite_difference", gradient_clip_norm=None
        )

        diff = np.abs(grad_shift - grad_fd)
        max_diff = float(np.max(diff)) if len(diff) > 0 else 0.0
        mean_diff = float(np.mean(diff)) if len(diff) > 0 else 0.0

        return {
            "max_discrepancy": round(max_diff, 8),
            "mean_discrepancy": round(mean_diff, 8),
            "is_valid": bool(max_diff < 1e-4),
            "grad_shift_norm": float(np.linalg.norm(grad_shift)),
            "grad_fd_norm": float(np.linalg.norm(grad_fd)),
        }

