"""
model.py - High-Level Quantum Neural Network (QNN) Model Interface.

Wraps the hybrid quantum-classical architecture, configuration, training,
prediction, and weight persistence into a clean Scikit-Learn / PyTorch compatible interface.
"""

from __future__ import annotations
from typing import Dict, Any, Optional, List, Tuple
import numpy as np

from .config import QNNConfig, HybridArchitectureConfig, TrainingConfig
from .hybrid_network import HybridQNNNetwork
from .trainer import QNNTrainer, QNNTrainingResult


class QuantumNeuralNetwork:
    """
    Unified high-level Quantum Neural Network model.
    """

    def __init__(self, config: Optional[QNNConfig] = None):
        self.config = config or QNNConfig()
        self.network = HybridQNNNetwork(self.config.architecture)
        self.trainer = QNNTrainer(self.network, self.config.training)
        self.training_result: Optional[QNNTrainingResult] = None

    @property
    def total_parameters(self) -> int:
        return self.network.total_param_count

    @property
    def quantum_parameters(self) -> int:
        return self.network.quantum_param_count

    def fit(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
    ) -> QNNTrainingResult:
        """Trains the hybrid quantum-classical model."""
        res = self.trainer.fit(X_train, y_train, X_val=X_val, y_val=y_val)
        self.training_result = res
        return res

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Generates predictions for inputs X."""
        return self.network.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Returns class probabilities for inputs X (classification tasks only)."""
        return self.network.predict_proba(X)

    def get_weights(self) -> np.ndarray:
        """Returns current flat parameter array."""
        return self.network.get_flat_parameters().copy()

    def set_weights(self, weights: np.ndarray) -> None:
        """Loads flat parameter array into the model."""
        self.network.set_flat_parameters(weights)

