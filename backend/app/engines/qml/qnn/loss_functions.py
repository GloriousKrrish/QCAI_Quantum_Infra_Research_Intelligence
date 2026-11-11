"""
loss_functions.py - Loss Functions & Output Derivatives for Quantum Neural Networks.

Supports:
  1. BinaryCrossEntropyLoss (Binary Classification)
  2. CategoricalCrossEntropyLoss (Multiclass Classification)
  3. MeanSquaredErrorLoss (Continuous Regression)
  4. MeanAbsoluteErrorLoss (Robust Continuous Regression)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Tuple, Union
import numpy as np


class BaseLossFunction(ABC):
    """Abstract interface for QNN loss functions."""

    @abstractmethod
    def __call__(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Computes scalar loss over batch."""
        pass

    @abstractmethod
    def compute_loss_and_grad_wrt_logits(
        self, y_true: np.ndarray, y_pred: np.ndarray
    ) -> Tuple[float, np.ndarray]:
        """
        Computes scalar loss and gradient dL / dh with respect to classical pre-activation logits h.
        """
        pass


class BinaryCrossEntropyLoss(BaseLossFunction):
    """
    Binary Cross-Entropy Loss with numerically stabilized sigmoid logit derivative.
    
    L = -1/N sum [ y * log(p + eps) + (1 - y) * log(1 - p + eps) ]
    dL / dh = p - y
    """

    EPSILON = 1e-12

    def __call__(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        y_t = np.asarray(y_true, dtype=float).ravel()
        # y_pred can be (N, 2) or (N,)
        p = y_pred[:, 1] if y_pred.ndim > 1 and y_pred.shape[1] == 2 else y_pred.ravel()
        p = np.clip(p, self.EPSILON, 1.0 - self.EPSILON)
        loss = -np.mean(y_t * np.log(p) + (1.0 - y_t) * np.log(1.0 - p))
        return float(loss)

    def compute_loss_and_grad_wrt_logits(
        self, y_true: np.ndarray, y_pred: np.ndarray
    ) -> Tuple[float, np.ndarray]:
        loss = self(y_true, y_pred)
        y_t = np.asarray(y_true, dtype=float).ravel()
        p = y_pred[:, 1] if y_pred.ndim > 1 and y_pred.shape[1] == 2 else y_pred.ravel()
        N = len(y_t)
        # Gradient dL / dh has shape (N, 1)
        grad_h = (p - y_t) / max(1, N)
        return loss, grad_h.reshape(-1, 1)


class CategoricalCrossEntropyLoss(BaseLossFunction):
    """
    Categorical Cross-Entropy Loss with stabilized softmax logit derivative.
    
    L = -1/N sum_i sum_c y_ic * log(p_ic + eps)
    dL / dh_c = p_c - y_c
    """

    EPSILON = 1e-12

    def __call__(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        y_t = np.asarray(y_true, dtype=int).ravel()
        N, C = y_pred.shape
        p = np.clip(y_pred, self.EPSILON, 1.0)
        # Select probabilities corresponding to true class
        true_probs = p[np.arange(N), y_t]
        loss = -np.mean(np.log(true_probs))
        return float(loss)

    def compute_loss_and_grad_wrt_logits(
        self, y_true: np.ndarray, y_pred: np.ndarray
    ) -> Tuple[float, np.ndarray]:
        loss = self(y_true, y_pred)
        y_t = np.asarray(y_true, dtype=int).ravel()
        N, C = y_pred.shape
        # One-hot encoding of y_true
        one_hot = np.zeros((N, C), dtype=float)
        one_hot[np.arange(N), y_t] = 1.0
        # Gradient dL / dh has shape (N, C)
        grad_h = (y_pred - one_hot) / max(1, N)
        return loss, grad_h


class MeanSquaredErrorLoss(BaseLossFunction):
    """
    Mean Squared Error Loss for continuous regression.
    
    L = 1/N sum_i (y_i - y_hat_i)^2
    dL / dh = 2/N (y_hat - y)
    """

    def __call__(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        y_t = np.asarray(y_true, dtype=float).ravel()
        y_p = np.asarray(y_pred, dtype=float).ravel()
        return float(np.mean((y_t - y_p) ** 2))

    def compute_loss_and_grad_wrt_logits(
        self, y_true: np.ndarray, y_pred: np.ndarray
    ) -> Tuple[float, np.ndarray]:
        loss = self(y_true, y_pred)
        y_t = np.asarray(y_true, dtype=float).ravel()
        y_p = np.asarray(y_pred, dtype=float).ravel()
        N = len(y_t)
        grad_h = (2.0 * (y_p - y_t) / max(1, N)).reshape(-1, 1)
        return loss, grad_h


class MeanAbsoluteErrorLoss(BaseLossFunction):
    """
    Mean Absolute Error Loss for continuous regression.
    
    L = 1/N sum_i |y_i - y_hat_i|
    dL / dh = 1/N sign(y_hat - y)
    """

    def __call__(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        y_t = np.asarray(y_true, dtype=float).ravel()
        y_p = np.asarray(y_pred, dtype=float).ravel()
        return float(np.mean(np.abs(y_t - y_p)))

    def compute_loss_and_grad_wrt_logits(
        self, y_true: np.ndarray, y_pred: np.ndarray
    ) -> Tuple[float, np.ndarray]:
        loss = self(y_true, y_pred)
        y_t = np.asarray(y_true, dtype=float).ravel()
        y_p = np.asarray(y_pred, dtype=float).ravel()
        N = len(y_t)
        grad_h = (np.sign(y_p - y_t) / max(1, N)).reshape(-1, 1)
        return loss, grad_h


def get_loss_function(name: str, task_type: str = "binary_classification") -> BaseLossFunction:
    """Factory resolver for loss functions."""
    clean = name.lower().strip()
    if clean == "auto":
        if task_type == "binary_classification":
            return BinaryCrossEntropyLoss()
        elif task_type == "multiclass_classification":
            return CategoricalCrossEntropyLoss()
        elif task_type == "regression":
            return MeanSquaredErrorLoss()
        return MeanSquaredErrorLoss()

    if clean in ("bce", "binary_cross_entropy"):
        return BinaryCrossEntropyLoss()
    elif clean in ("ce", "categorical_cross_entropy", "cross_entropy"):
        return CategoricalCrossEntropyLoss()
    elif clean in ("mse", "mean_squared_error"):
        return MeanSquaredErrorLoss()
    elif clean in ("mae", "mean_absolute_error"):
        return MeanAbsoluteErrorLoss()
    raise ValueError(f"Unknown loss function '{name}'. Supported: 'auto', 'bce', 'ce', 'mse', 'mae'.")

