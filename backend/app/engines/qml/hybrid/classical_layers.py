"""
classical_layers.py - Classical Neural Layers and Preprocessors for Hybrid Pipelines.

Implements differentiable classical components (dense, batch norm, dropout, preprocessing)
that compose seamlessly with quantum encoding and variational quantum layers.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Tuple, List
import numpy as np

from .config import ClassicalLayerConfig, ClassicalLayerType, ActivationType


class BaseClassicalLayer(ABC):
    """Abstract interface for differentiable classical layers."""

    @abstractmethod
    def forward(self, x: np.ndarray, training: bool = True) -> np.ndarray:
        """Forward pass computing layer activations."""
        pass

    @abstractmethod
    def backward(self, grad_output: np.ndarray) -> Tuple[np.ndarray, Optional[Dict[str, np.ndarray]]]:
        """
        Backward pass computing input gradient and parameter gradients.
        Returns: (grad_input, {param_name: grad_tensor})
        """
        pass

    @property
    def param_count(self) -> int:
        return 0

    def get_params(self) -> np.ndarray:
        return np.array([], dtype=float)

    def set_params(self, params: np.ndarray) -> None:
        pass


class ClassicalPreprocessingLayer(BaseClassicalLayer):
    """
    Leakage-free classical data preprocessor.
    Supports MinMax scaling (e.g. to [0, pi] for angle encoding), Standardization, and PCA.
    """

    def __init__(
        self,
        method: str = "minmax",
        feature_range: Tuple[float, float] = (0.0, np.pi),
        pca_components: Optional[int] = None,
    ):
        self.method = method.lower()
        self.feature_range = feature_range
        self.pca_components = pca_components

        # Fitted statistics (strictly fitted on training fold!)
        self.is_fitted = False
        self.mean_: Optional[np.ndarray] = None
        self.scale_: Optional[np.ndarray] = None
        self.data_min_: Optional[np.ndarray] = None
        self.data_max_: Optional[np.ndarray] = None
        self.components_: Optional[np.ndarray] = None

    def fit(self, X: np.ndarray) -> ClassicalPreprocessingLayer:
        X_arr = np.asarray(X, dtype=float)
        if self.method == "standardize":
            self.mean_ = np.mean(X_arr, axis=0)
            self.scale_ = np.std(X_arr, axis=0)
            self.scale_[self.scale_ < 1e-8] = 1.0
        elif self.method == "minmax":
            self.data_min_ = np.min(X_arr, axis=0)
            self.data_max_ = np.max(X_arr, axis=0)
            diff = self.data_max_ - self.data_min_
            diff[diff < 1e-8] = 1.0
            self.scale_ = diff
        elif self.method == "pca" and self.pca_components:
            self.mean_ = np.mean(X_arr, axis=0)
            X_centered = X_arr - self.mean_
            _, _, Vt = np.linalg.svd(X_centered, full_matrices=False)
            self.components_ = Vt[:self.pca_components]
        self.is_fitted = True
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("PreprocessingLayer must be fitted before transform.")
        X_arr = np.asarray(X, dtype=float)

        if self.method == "standardize":
            return (X_arr - self.mean_) / self.scale_
        elif self.method == "minmax":
            r_min, r_max = self.feature_range
            norm = (X_arr - self.data_min_) / self.scale_
            return norm * (r_max - r_min) + r_min
        elif self.method == "pca" and self.components_ is not None:
            return np.dot(X_arr - self.mean_, self.components_.T)
        return X_arr

    def forward(self, x: np.ndarray, training: bool = True) -> np.ndarray:
        if not self.is_fitted:
            self.fit(x)
        return self.transform(x)

    def backward(self, grad_output: np.ndarray) -> Tuple[np.ndarray, Optional[Dict[str, np.ndarray]]]:
        # Preprocessing gradient: approximate linear pass-through scaled by transformation
        if self.method == "minmax" and self.scale_ is not None:
            r_min, r_max = self.feature_range
            grad_in = grad_output * ((r_max - r_min) / self.scale_)
            return grad_in, None
        return grad_output, None


class ClassicalDenseLayer(BaseClassicalLayer):
    """
    Fully-connected classical affine layer: y = act(x W + b).
    Supports exact backpropagation through multiple activation functions.
    """

    def __init__(
        self,
        in_features: int,
        out_features: int,
        activation: ActivationType = ActivationType.RELU,
        use_bias: bool = True,
        seed: int = 42,
    ):
        self.in_features = in_features
        self.out_features = out_features
        self.activation = activation
        self.use_bias = use_bias

        # Xavier/He parameter initialization
        rng = np.random.RandomState(seed)
        limit = np.sqrt(6.0 / (in_features + out_features))
        self.W = rng.uniform(-limit, limit, size=(in_features, out_features))
        self.b = np.zeros(out_features, dtype=float) if use_bias else None

        # Caches for backward pass
        self._last_input: Optional[np.ndarray] = None
        self._last_z: Optional[np.ndarray] = None
        self._last_act: Optional[np.ndarray] = None

    @property
    def param_count(self) -> int:
        return self.W.size + (self.b.size if self.b is not None else 0)

    def get_params(self) -> np.ndarray:
        if self.b is not None:
            return np.concatenate([self.W.ravel(), self.b.ravel()])
        return self.W.ravel()

    def set_params(self, params: np.ndarray) -> None:
        p = np.asarray(params, dtype=float)
        w_size = self.W.size
        self.W = p[:w_size].reshape(self.in_features, self.out_features)
        if self.use_bias and self.b is not None:
            self.b = p[w_size:w_size + self.out_features].copy()

    def _apply_activation(self, z: np.ndarray) -> np.ndarray:
        act = self.activation
        if act == ActivationType.LINEAR:
            return z
        elif act == ActivationType.RELU:
            return np.maximum(0.0, z)
        elif act == ActivationType.LEAKY_RELU:
            return np.where(z > 0, z, z * 0.01)
        elif act == ActivationType.SIGMOID:
            z_clipped = np.clip(z, -50.0, 50.0)
            return 1.0 / (1.0 + np.exp(-z_clipped))
        elif act == ActivationType.TANH:
            return np.tanh(z)
        elif act == ActivationType.SOFTMAX:
            # Numerically stable softmax along last dimension
            exp_z = np.exp(z - np.max(z, axis=-1, keepdims=True))
            return exp_z / np.sum(exp_z, axis=-1, keepdims=True)
        return z

    def _activation_derivative(self, z: np.ndarray, a: np.ndarray) -> np.ndarray:
        act = self.activation
        if act == ActivationType.LINEAR:
            return np.ones_like(z)
        elif act == ActivationType.RELU:
            return (z > 0.0).astype(float)
        elif act == ActivationType.LEAKY_RELU:
            return np.where(z > 0.0, 1.0, 0.01)
        elif act == ActivationType.SIGMOID:
            return a * (1.0 - a)
        elif act == ActivationType.TANH:
            return 1.0 - a ** 2
        elif act == ActivationType.SOFTMAX:
            # When combined with cross-entropy, softmax derivative is handled directly.
            # Here provided as diagonal identity fallback.
            return a * (1.0 - a)
        return np.ones_like(z)

    def forward(self, x: np.ndarray, training: bool = True) -> np.ndarray:
        x_arr = np.asarray(x, dtype=float)
        if x_arr.ndim == 1:
            x_arr = x_arr.reshape(1, -1)

        z = np.dot(x_arr, self.W)
        if self.use_bias and self.b is not None:
            z = z + self.b

        a = self._apply_activation(z)

        if training:
            self._last_input = x_arr
            self._last_z = z
            self._last_act = a

        return a

    def backward(self, grad_output: np.ndarray) -> Tuple[np.ndarray, Optional[Dict[str, np.ndarray]]]:
        if self._last_input is None or self._last_z is None or self._last_act is None:
            raise RuntimeError("DenseLayer forward() must be called before backward().")

        grad_out = np.asarray(grad_output, dtype=float)
        if grad_out.ndim == 1:
            grad_out = grad_out.reshape(1, -1)

        # Delta through activation
        d_act = self._activation_derivative(self._last_z, self._last_act)
        delta = grad_out * d_act

        # Parameter gradients
        grad_W = np.dot(self._last_input.T, delta)
        grad_b = np.sum(delta, axis=0) if self.use_bias else None

        # Gradient with respect to input
        grad_input = np.dot(delta, self.W.T)

        grads = {"W": grad_W}
        if grad_b is not None:
            grads["b"] = grad_b

        return grad_input, grads


class ClassicalDropoutLayer(BaseClassicalLayer):
    """Dropout regularization for deep hybrid networks."""

    def __init__(self, p: float = 0.1, seed: int = 42):
        self.p = p
        self.seed = seed
        self._rng = np.random.RandomState(seed)
        self._mask: Optional[np.ndarray] = None

    def forward(self, x: np.ndarray, training: bool = True) -> np.ndarray:
        if not training or self.p <= 0.0:
            return x
        self._mask = (self._rng.uniform(0.0, 1.0, size=x.shape) >= self.p).astype(float)
        return (x * self._mask) / (1.0 - self.p)

    def backward(self, grad_output: np.ndarray) -> Tuple[np.ndarray, Optional[Dict[str, np.ndarray]]]:
        if self._mask is None or self.p <= 0.0:
            return grad_output, None
        return (grad_output * self._mask) / (1.0 - self.p), None
