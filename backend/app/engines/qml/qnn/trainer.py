"""
trainer.py - Hybrid Classical-Quantum Optimization Training Engine for QNN.

Supports:
  1. Adam (First and Second Moment Adaptive Optimization)
  2. COBYLA (Constrained Optimization By Linear Approximation)
  3. L-BFGS-B (Limited-memory BFGS with Bounds)

Features:
  - Exact parameter-shift analytical quantum gradients
  - Classical backpropagation for post-processing layers
  - Mini-batch or full-batch gradient descent
  - Adaptive early stopping with patience and min_delta
  - Task-aware metric tracking (Accuracy for classification, R^2 for regression)
  - Quantum circuit evaluation telemetry
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
import time
import numpy as np
from scipy.optimize import minimize

from .config import TrainingConfig
from .hybrid_network import HybridQNNNetwork
from .loss_functions import get_loss_function, BaseLossFunction
from .gradients import QNNGradientEngine


@dataclass
class QNNTrainingResult:
    """Telemetry and outcome returned by the QNN training engine."""
    success: bool
    status: str
    iterations: int
    final_train_loss: float
    final_val_loss: Optional[float]
    final_train_metric: float
    final_val_metric: Optional[float]
    metric_name: str
    best_weights: np.ndarray
    total_training_time_ms: float
    quantum_evaluations: int
    history: List[Dict[str, Any]] = field(default_factory=list)


class QNNTrainer:
    """
    Orchestrates the hybrid classical-quantum training loop for QNN.
    """

    def __init__(
        self,
        network: HybridQNNNetwork,
        config: Optional[TrainingConfig] = None,
    ):
        self.network = network
        self.config = config or TrainingConfig()
        self.loss_fn: BaseLossFunction = get_loss_function(
            self.config.loss_function, task_type=self.network.task_type
        )
        self.quantum_evaluations = 0

    def _compute_metric(self, y_true: np.ndarray, y_pred: np.ndarray) -> Tuple[str, float]:
        """Computes task-specific evaluation metric."""
        if self.network.task_type in ("binary_classification", "multiclass_classification"):
            # Hard predictions accuracy
            preds = self.network.predict(y_true_inputs := y_pred) if isinstance(y_pred, np.ndarray) and y_pred.ndim > 1 else y_pred
            acc = float(np.mean(preds == y_true))
            return "accuracy", acc
        else:
            # Continuous regression: R^2 Score
            y_t = np.asarray(y_true, dtype=float).ravel()
            y_p = np.asarray(y_pred, dtype=float).ravel()
            ss_tot = np.sum((y_t - np.mean(y_t)) ** 2)
            ss_res = np.sum((y_t - y_p) ** 2)
            if ss_tot < 1e-8:
                r2 = 1.0 if ss_res < 1e-8 else 0.0
            else:
                r2 = float(1.0 - (ss_res / ss_tot))
            return "r2", r2

    def fit(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
    ) -> QNNTrainingResult:
        """Executes classical parameter optimization over the quantum-classical network."""
        t_start = time.perf_counter()
        X_tr = np.asarray(X_train, dtype=float)
        y_tr = np.asarray(y_train)
        has_val = X_val is not None and y_val is not None
        if has_val:
            X_v = np.asarray(X_val, dtype=float)
            y_v = np.asarray(y_val)

        opt_name = self.config.optimizer.upper()
        history: List[Dict[str, Any]] = []
        best_loss = float("inf")
        best_weights = self.network.get_flat_parameters().copy()
        patience_counter = 0

        current_weights = self.network.get_flat_parameters().copy()

        # ── Optimization Loop Dispatch ────────────────────────────────
        if opt_name == "ADAM":
            result = self._fit_adam(X_tr, y_tr, X_val, y_val, t_start)
        elif opt_name in ("COBYLA", "L-BFGS-B"):
            result = self._fit_scipy(X_tr, y_tr, X_val, y_val, opt_name, t_start)
        else:
            result = self._fit_adam(X_tr, y_tr, X_val, y_val, t_start)

        return result

    def _fit_adam(
        self,
        X_tr: np.ndarray,
        y_tr: np.ndarray,
        X_v: Optional[np.ndarray],
        y_v: Optional[np.ndarray],
        t_start: float,
    ) -> QNNTrainingResult:
        """Adam optimizer implementation with exact parameter-shift gradients."""
        has_val = X_v is not None and y_v is not None
        lr = self.config.learning_rate
        beta1 = 0.9
        beta2 = 0.999
        eps = 1e-8
        batch_size = self.config.batch_size
        num_samples = len(X_tr)

        weights = self.network.get_flat_parameters().copy()
        m = np.zeros_like(weights)
        v = np.zeros_like(weights)

        best_loss = float("inf")
        best_weights = weights.copy()
        patience_counter = 0
        history: List[Dict[str, Any]] = []
        metric_name = "accuracy" if self.network.task_type != "regression" else "r2"

        for iteration in range(1, self.config.max_iter + 1):
            t_iter_start = time.perf_counter()

            # Batch selection
            if batch_size is not None and batch_size < num_samples:
                indices = np.random.choice(num_samples, size=batch_size, replace=False)
                X_batch, y_batch = X_tr[indices], y_tr[indices]
            else:
                X_batch, y_batch = X_tr, y_tr

            # Compute loss and analytical parameter-shift gradient
            loss_train, grad = QNNGradientEngine.compute_hybrid_gradient(
                self.network, X_batch, y_batch, self.loss_fn
            )
            # Circuit evaluations count: N forward + 2 * P_q * N
            self.quantum_evaluations += len(X_batch) * (1 + 2 * self.network.quantum_param_count)

            # Adam update equations
            m = beta1 * m + (1.0 - beta1) * grad
            v = beta2 * v + (1.0 - beta2) * (grad ** 2)
            m_hat = m / (1.0 - (beta1 ** iteration))
            v_hat = v / (1.0 - (beta2 ** iteration))

            weights -= lr * m_hat / (np.sqrt(v_hat) + eps)
            self.network.set_flat_parameters(weights)

            # Evaluate epoch metrics
            y_pred_tr = self.network.predict(X_tr)
            _, train_metric = self._compute_metric(y_tr, y_pred_tr)

            val_loss = None
            val_metric = None
            if has_val:
                y_pred_v_raw = self.network.forward_batch(X_v)
                val_loss = float(self.loss_fn(y_v, y_pred_v_raw))
                y_pred_v = self.network.predict(X_v)
                _, val_metric = self._compute_metric(y_v, y_pred_v)
                self.quantum_evaluations += len(X_v)

            target_eval_loss = val_loss if has_val and val_loss is not None else loss_train

            # Early stopping check
            if target_eval_loss < (best_loss - self.config.min_delta):
                best_loss = target_eval_loss
                best_weights = weights.copy()
                patience_counter = 0
            else:
                patience_counter += 1

            elapsed_ms = (time.perf_counter() - t_iter_start) * 1000.0
            history.append({
                "iteration": iteration,
                "train_loss": round(float(loss_train), 5),
                "val_loss": round(float(val_loss), 5) if val_loss is not None else None,
                "train_metric": round(float(train_metric), 4),
                "val_metric": round(float(val_metric), 4) if val_metric is not None else None,
                "elapsed_ms": round(elapsed_ms, 2),
            })

            if self.config.early_stopping and patience_counter >= self.config.patience:
                break

        # Restore best weights
        self.network.set_flat_parameters(best_weights)
        total_time_ms = (time.perf_counter() - t_start) * 1000.0

        last_rec = history[-1]
        return QNNTrainingResult(
            success=True,
            status="CONVERGED" if patience_counter >= self.config.patience else "MAX_ITER_REACHED",
            iterations=len(history),
            final_train_loss=last_rec["train_loss"],
            final_val_loss=last_rec["val_loss"],
            final_train_metric=last_rec["train_metric"],
            final_val_metric=last_rec["val_metric"],
            metric_name=metric_name,
            best_weights=best_weights,
            total_training_time_ms=round(total_time_ms, 2),
            quantum_evaluations=self.quantum_evaluations,
            history=history,
        )

    def _fit_scipy(
        self,
        X_tr: np.ndarray,
        y_tr: np.ndarray,
        X_v: Optional[np.ndarray],
        y_v: Optional[np.ndarray],
        method: str,
        t_start: float,
    ) -> QNNTrainingResult:
        """Optimization via SciPy minimize (COBYLA or L-BFGS-B)."""
        has_val = X_v is not None and y_v is not None
        history: List[Dict[str, Any]] = []
        iter_counter = 0
        best_loss = float("inf")
        best_weights = self.network.get_flat_parameters().copy()
        metric_name = "accuracy" if self.network.task_type != "regression" else "r2"

        def objective_and_grad(w: np.ndarray):
            nonlocal iter_counter, best_loss, best_weights
            t_it_start = time.perf_counter()
            self.network.set_flat_parameters(w)

            if method == "COBYLA":
                # COBYLA is derivative-free
                y_pred = self.network.forward_batch(X_tr)
                loss = float(self.loss_fn(y_tr, y_pred))
                self.quantum_evaluations += len(X_tr)
                grad = None
            else:
                # L-BFGS-B uses parameter-shift gradient
                loss, grad = QNNGradientEngine.compute_hybrid_gradient(
                    self.network, X_tr, y_tr, self.loss_fn
                )
                self.quantum_evaluations += len(X_tr) * (1 + 2 * self.network.quantum_param_count)

            iter_counter += 1
            y_pred_tr = self.network.predict(X_tr)
            _, tr_metric = self._compute_metric(y_tr, y_pred_tr)

            val_loss = None
            val_metric = None
            if has_val:
                y_pred_v_raw = self.network.forward_batch(X_v)
                val_loss = float(self.loss_fn(y_v, y_pred_v_raw))
                y_pred_v = self.network.predict(X_v)
                _, val_metric = self._compute_metric(y_v, y_pred_v)
                self.quantum_evaluations += len(X_v)

            if loss < best_loss:
                best_loss = loss
                best_weights = w.copy()

            elapsed_ms = (time.perf_counter() - t_it_start) * 1000.0
            history.append({
                "iteration": iter_counter,
                "train_loss": round(float(loss), 5),
                "val_loss": round(float(val_loss), 5) if val_loss is not None else None,
                "train_metric": round(float(tr_metric), 4),
                "val_metric": round(float(val_metric), 4) if val_metric is not None else None,
                "elapsed_ms": round(elapsed_ms, 2),
            })

            return (loss, grad) if grad is not None else loss

        init_weights = self.network.get_flat_parameters().copy()
        opts = {"maxiter": self.config.max_iter}
        if method == "COBYLA":
            opts["rhobeg"] = 0.2

        minimize(
            objective_and_grad,
            init_weights,
            method=method,
            jac=(method == "L-BFGS-B"),
            options=opts,
        )

        self.network.set_flat_parameters(best_weights)
        total_time_ms = (time.perf_counter() - t_start) * 1000.0
        last_rec = history[-1] if history else {
            "train_loss": 0.0, "val_loss": None, "train_metric": 0.0, "val_metric": None
        }

        return QNNTrainingResult(
            success=True,
            status=f"{method}_COMPLETED",
            iterations=len(history),
            final_train_loss=last_rec["train_loss"],
            final_val_loss=last_rec["val_loss"],
            final_train_metric=last_rec["train_metric"],
            final_val_metric=last_rec["val_metric"],
            metric_name=metric_name,
            best_weights=best_weights,
            total_training_time_ms=round(total_time_ms, 2),
            quantum_evaluations=self.quantum_evaluations,
            history=history,
        )

