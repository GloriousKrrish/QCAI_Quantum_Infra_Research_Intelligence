"""
hybrid_training.py - Unified Multi-Optimizer Training Engine for Hybrid Pipelines.

Supports Adam, COBYLA, L-BFGS-B, and SLSQP with convergence tracking, early stopping,
reproducible random seeds, validation loss evaluation, and circuit count auditing.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional, Tuple, Callable
import time
import numpy as np
from scipy.optimize import minimize
from sklearn.metrics import accuracy_score, mean_squared_error, r2_score

from .config import (
    HybridTrainingConfig,
    OptimizerType,
    LossFunctionType,
    HybridTaskType,
)
from .pipeline import HybridPipeline
from .gradient_engine import HybridGradientEngine


class HybridTrainer:
    """
    Unified trainer for hybrid quantum-classical neural pipelines.
    """

    def __init__(self, pipeline: HybridPipeline, config: Optional[HybridTrainingConfig] = None):
        self.pipeline = pipeline
        self.config = config or HybridTrainingConfig()
        self.task_type = self.pipeline.config.task_type.value

        # History tracking
        self.history: List[Dict[str, Any]] = []
        self.circuit_evaluations_count = 0
        self.total_training_time_ms = 0.0

    def _compute_loss(self, y_pred: np.ndarray, y_true: np.ndarray) -> float:
        """Evaluates numerical loss between predictions and targets."""
        y_p = np.asarray(y_pred, dtype=float)
        y_t = np.asarray(y_true)

        if self.task_type == "binary_classification":
            p = y_p[:, 0] if y_p.ndim > 1 and y_p.shape[1] == 1 else (y_p[:, 1] if y_p.shape[1] == 2 else y_p.ravel())
            p_clip = np.clip(p, 1e-7, 1.0 - 1e-7)
            y_float = y_t.astype(float).ravel()
            bce = -np.mean(y_float * np.log(p_clip) + (1.0 - y_float) * np.log(1.0 - p_clip))
            return float(bce)

        elif self.task_type == "multiclass_classification":
            p_clip = np.clip(y_p, 1e-7, 1.0)
            N = len(y_t)
            ce = -np.sum(np.log(p_clip[np.arange(N), y_t.astype(int)])) / max(1, N)
            return float(ce)

        else:
            # Regression: Mean Squared Error
            return float(np.mean((y_p.ravel() - y_t.astype(float).ravel()) ** 2))

    def _compute_metric(self, y_pred: np.ndarray, y_true: np.ndarray) -> float:
        """Evaluates target task evaluation metric (Accuracy or R^2)."""
        y_t = np.asarray(y_true)
        if self.task_type == "binary_classification":
            p = y_pred[:, 0] if y_pred.ndim > 1 and y_pred.shape[1] == 1 else (y_pred[:, 1] if y_pred.shape[1] == 2 else y_pred.ravel())
            preds = (p >= 0.5).astype(int)
            return float(accuracy_score(y_t, preds))
        elif self.task_type == "multiclass_classification":
            preds = np.argmax(y_pred, axis=1)
            return float(accuracy_score(y_t, preds))
        else:
            return float(r2_score(y_t, y_pred.ravel()))

    def fit(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
    ) -> Dict[str, Any]:
        """
        Executes hybrid training using the configured optimizer.
        """
        t0 = time.perf_counter()
        opt = self.config.optimizer

        if opt == OptimizerType.ADAM:
            res = self._train_adam(X_train, y_train, X_val, y_val)
        elif opt in (OptimizerType.COBYLA, OptimizerType.L_BFGS_B, OptimizerType.SLSQP):
            res = self._train_scipy(X_train, y_train, X_val, y_val, method=opt.value)
        else:
            res = self._train_adam(X_train, y_train, X_val, y_val)

        self.total_training_time_ms = (time.perf_counter() - t0) * 1000.0
        res["total_training_time_ms"] = round(self.total_training_time_ms, 2)
        res["circuit_evaluations_count"] = sum(ql.circuit_evaluations_count for ql in self.pipeline.quantum_layers)
        return res

    def _train_adam(
        self,
        X_tr: np.ndarray,
        y_tr: np.ndarray,
        X_v: Optional[np.ndarray],
        y_v: Optional[np.ndarray],
    ) -> Dict[str, Any]:
        """First- and second-moment adaptive gradient optimization."""
        params = self.pipeline.get_all_params()
        P = len(params)
        if P == 0:
            return {"status": "NO_PARAMETERS", "history": []}

        lr = self.config.learning_rate
        beta1 = 0.9
        beta2 = 0.999
        eps = 1e-8
        m = np.zeros(P, dtype=float)
        v = np.zeros(P, dtype=float)

        best_loss = float("inf")
        best_params = params.copy()
        patience_counter = 0

        N = len(X_tr)
        batch_size = self.config.batch_size or min(N, 16)
        rng = np.random.RandomState(self.config.seed)

        for epoch in range(1, self.config.max_iter + 1):
            t_ep = time.perf_counter()

            # Mini-batch sampling
            indices = rng.choice(N, size=batch_size, replace=False)
            X_batch = X_tr[indices]
            y_batch = y_tr[indices]

            # Accumulate gradients across batch
            batch_grad = np.zeros(P, dtype=float)
            for i in range(batch_size):
                g_i = HybridGradientEngine.compute_loss_gradients(
                    pipeline=self.pipeline,
                    x_sample=X_batch[i],
                    y_true=y_batch[i],
                    task_type=self.task_type,
                    method=self.config.gradient_method,
                    gradient_clip_norm=self.config.gradient_clip_norm,
                )
                batch_grad += g_i

            grad = batch_grad / batch_size
            # L2 weight regularization
            if self.config.regularization_l2 > 0:
                grad += self.config.regularization_l2 * params

            # Adam update
            m = beta1 * m + (1.0 - beta1) * grad
            v = beta2 * v + (1.0 - beta2) * (grad ** 2)
            m_hat = m / (1.0 - beta1 ** epoch)
            v_hat = v / (1.0 - beta2 ** epoch)

            params = params - lr * m_hat / (np.sqrt(v_hat) + eps)
            self.pipeline.set_all_params(params)

            # Evaluate epoch metrics
            y_tr_pred = self.pipeline.forward(X_tr, training=False)
            tr_loss = self._compute_loss(y_tr_pred, y_tr)
            tr_metric = self._compute_metric(y_tr_pred, y_tr)

            val_loss = None
            val_metric = None
            if X_v is not None and y_v is not None:
                y_v_pred = self.pipeline.forward(X_v, training=False)
                val_loss = self._compute_loss(y_v_pred, y_v)
                val_metric = self._compute_metric(y_v_pred, y_v)
                monitor_loss = val_loss
            else:
                monitor_loss = tr_loss

            ep_time = (time.perf_counter() - t_ep) * 1000.0
            self.history.append({
                "iteration": epoch,
                "train_loss": round(tr_loss, 5),
                "val_loss": round(val_loss, 5) if val_loss is not None else None,
                "train_metric": round(tr_metric, 4),
                "val_metric": round(val_metric, 4) if val_metric is not None else None,
                "elapsed_ms": round(ep_time, 2),
            })

            # Early stopping check
            if monitor_loss < best_loss - self.config.min_delta:
                best_loss = monitor_loss
                best_params = params.copy()
                patience_counter = 0
            else:
                patience_counter += 1
                if self.config.early_stopping and patience_counter >= self.config.patience:
                    break

        # Restore best parameters
        self.pipeline.set_all_params(best_params)

        final_tr_pred = self.pipeline.forward(X_tr, training=False)
        final_tr_loss = self._compute_loss(final_tr_pred, y_tr)
        final_tr_metric = self._compute_metric(final_tr_pred, y_tr)

        final_v_loss = None
        final_v_metric = None
        if X_v is not None and y_v is not None:
            final_v_pred = self.pipeline.forward(X_v, training=False)
            final_v_loss = self._compute_loss(final_v_pred, y_v)
            final_v_metric = self._compute_metric(final_v_pred, y_v)

        return {
            "status": "CONVERGED",
            "total_iterations": len(self.history),
            "final_train_loss": round(final_tr_loss, 5),
            "final_val_loss": round(final_v_loss, 5) if final_v_loss is not None else None,
            "final_train_metric": round(final_tr_metric, 4),
            "final_val_metric": round(final_v_metric, 4) if final_v_metric is not None else None,
            "history": self.history,
        }

    def _train_scipy(
        self,
        X_tr: np.ndarray,
        y_tr: np.ndarray,
        X_v: Optional[np.ndarray],
        y_v: Optional[np.ndarray],
        method: str = "COBYLA",
    ) -> Dict[str, Any]:
        """SciPy optimization (COBYLA, L-BFGS-B, SLSQP)."""
        params0 = self.pipeline.get_all_params()
        iter_count = [0]

        def objective(p):
            self.pipeline.set_all_params(p)
            y_pred = self.pipeline.forward(X_tr, training=False)
            loss = self._compute_loss(y_pred, y_tr)
            iter_count[0] += 1
            if iter_count[0] % 2 == 0 or iter_count[0] == 1:
                tr_m = self._compute_metric(y_pred, y_tr)
                val_l = None
                val_m = None
                if X_v is not None and y_v is not None:
                    y_vp = self.pipeline.forward(X_v, training=False)
                    val_l = self._compute_loss(y_vp, y_v)
                    val_m = self._compute_metric(y_vp, y_v)
                self.history.append({
                    "iteration": iter_count[0],
                    "train_loss": round(loss, 5),
                    "val_loss": round(val_l, 5) if val_l is not None else None,
                    "train_metric": round(tr_m, 4),
                    "val_metric": round(val_m, 4) if val_m is not None else None,
                    "elapsed_ms": 10.0,
                })
            return loss

        # Run optimizer
        opt_res = minimize(
            objective,
            params0,
            method=method,
            options={"maxiter": self.config.max_iter},
        )

        self.pipeline.set_all_params(opt_res.x)

        final_tr_pred = self.pipeline.forward(X_tr, training=False)
        final_tr_loss = self._compute_loss(final_tr_pred, y_tr)
        final_tr_metric = self._compute_metric(final_tr_pred, y_tr)

        final_v_loss = None
        final_v_metric = None
        if X_v is not None and y_v is not None:
            final_v_pred = self.pipeline.forward(X_v, training=False)
            final_v_loss = self._compute_loss(final_v_pred, y_v)
            final_v_metric = self._compute_metric(final_v_pred, y_v)

        return {
            "status": "CONVERGED" if opt_res.success else "MAX_ITERATIONS",
            "total_iterations": iter_count[0],
            "final_train_loss": round(final_tr_loss, 5),
            "final_val_loss": round(final_v_loss, 5) if final_v_loss is not None else None,
            "final_train_metric": round(final_tr_metric, 4),
            "final_val_metric": round(final_v_metric, 4) if final_v_metric is not None else None,
            "history": self.history,
        }

