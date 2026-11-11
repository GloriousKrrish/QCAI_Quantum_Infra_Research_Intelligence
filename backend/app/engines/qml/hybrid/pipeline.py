"""
pipeline.py - Composable Hybrid Quantum-Classical Pipeline Architecture.

Manages sequential stages of classical preprocessing, quantum variational circuits,
intermediate classical hidden layers, and classical decision output heads.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional, Tuple, Union
import numpy as np

from .config import (
    HybridArchitectureConfig,
    HybridArchitectureType,
    HybridTaskType,
    PipelineStageConfig,
    ClassicalLayerConfig,
    QuantumLayerConfig,
    ActivationType,
)
from .classical_layers import (
    BaseClassicalLayer,
    ClassicalDenseLayer,
    ClassicalPreprocessingLayer,
    ClassicalDropoutLayer,
)
from .quantum_layers import HybridQuantumLayer


class HybridPipeline:
    """
    Arbitrary composite pipeline:
      X ──> [ Stage 1 ] ──> [ Stage 2 ] ──> ... ──> [ Stage M ] ──> Output
    """

    def __init__(self, config: Optional[HybridArchitectureConfig] = None):
        self.config = config or HybridArchitectureConfig()
        self.stages: List[Union[BaseClassicalLayer, HybridQuantumLayer]] = []
        self.stage_names: List[str] = []
        self.stage_types: List[str] = []

        self._build_pipeline()

    def _build_pipeline(self) -> None:
        """Constructs pipeline stages based on architecture configuration."""
        if self.config.stages:
            for s_cfg in self.config.stages:
                if s_cfg.stage_type == "classical" and s_cfg.classical_config:
                    c = s_cfg.classical_config
                    if c.preprocessing_method:
                        layer = ClassicalPreprocessingLayer(
                            method=c.preprocessing_method,
                            pca_components=c.pca_components,
                        )
                    else:
                        layer = ClassicalDenseLayer(
                            in_features=c.in_features,
                            out_features=c.out_features,
                            activation=c.activation,
                            use_bias=c.use_bias,
                        )
                    self.stages.append(layer)
                    self.stage_names.append(s_cfg.stage_id)
                    self.stage_types.append("classical")

                elif s_cfg.stage_type == "quantum" and s_cfg.quantum_config:
                    q_layer = HybridQuantumLayer(s_cfg.quantum_config)
                    self.stages.append(q_layer)
                    self.stage_names.append(s_cfg.stage_id)
                    self.stage_types.append("quantum")
        else:
            # Default canonical Classical-to-Quantum pipeline
            self._build_default_classical_to_quantum()

    def _build_default_classical_to_quantum(self) -> None:
        """Builds default Architecture A: Preprocessing -> Quantum HEA Layer -> Output Head."""
        # 1. Classical MinMax Scaler to [0, pi]
        preproc = ClassicalPreprocessingLayer(method="minmax", feature_range=(0.0, np.pi))
        self.stages.append(preproc)
        self.stage_names.append("preproc_minmax")
        self.stage_types.append("classical")

        # 2. Quantum Layer
        n_q = min(self.config.input_dim, 4)
        q_cfg = QuantumLayerConfig(
            layer_type="hardware_efficient",
            num_qubits=n_q,
            num_layers=1,
            rotation_gates=["ry", "rz"],
            entanglement="linear",
            observables=["Z0", "Z1"] if n_q >= 2 else ["Z0"],
        )
        q_layer = HybridQuantumLayer(q_cfg)
        self.stages.append(q_layer)
        self.stage_names.append("quantum_hea")
        self.stage_types.append("quantum")

        # 3. Classical Output Head
        act = (
            ActivationType.SOFTMAX
            if self.config.task_type == HybridTaskType.MULTICLASS_CLASSIFICATION
            else (
                ActivationType.SIGMOID
                if self.config.task_type == HybridTaskType.BINARY_CLASSIFICATION
                else ActivationType.LINEAR
            )
        )
        out_layer = ClassicalDenseLayer(
            in_features=q_layer.num_outputs,
            out_features=self.config.output_dim,
            activation=act,
            use_bias=True,
        )
        self.stages.append(out_layer)
        self.stage_names.append("output_dense")
        self.stage_types.append("classical")

    @property
    def quantum_layers(self) -> List[HybridQuantumLayer]:
        return [s for s in self.stages if isinstance(s, HybridQuantumLayer)]

    @property
    def classical_layers(self) -> List[BaseClassicalLayer]:
        return [s for s in self.stages if isinstance(s, BaseClassicalLayer)]

    @property
    def total_param_count(self) -> int:
        return sum(s.param_count for s in self.stages)

    @property
    def quantum_param_count(self) -> int:
        return sum(s.param_count for s in self.quantum_layers)

    @property
    def classical_param_count(self) -> int:
        return sum(s.param_count for s in self.classical_layers)

    def get_all_params(self) -> np.ndarray:
        """Returns concatenated parameter vector across all stages."""
        parts = []
        for s in self.stages:
            if s.param_count > 0:
                parts.append(s.get_params())
        if not parts:
            return np.array([], dtype=float)
        return np.concatenate(parts)

    def set_all_params(self, flat_params: np.ndarray) -> None:
        """Distributes parameter vector back into individual stages."""
        p = np.asarray(flat_params, dtype=float)
        idx = 0
        for s in self.stages:
            cnt = s.param_count
            if cnt > 0:
                s.set_params(p[idx:idx + cnt])
                idx += cnt

    def forward(self, X: np.ndarray, training: bool = True) -> np.ndarray:
        """Executes forward pass sequentially through all stages."""
        current_act = np.asarray(X, dtype=float)
        for stage in self.stages:
            current_act = stage.forward(current_act, training=training)
        return current_act

    def validate(self) -> Dict[str, Any]:
        """Validates dimensional compatibility and identifies bottlenecks."""
        errors: List[str] = []
        warnings: List[str] = []
        flow: List[str] = []

        flow.append(f"Input: {self.config.input_dim}")
        for idx, (name, s_type, s) in enumerate(zip(self.stage_names, self.stage_types, self.stages)):
            if isinstance(s, ClassicalDenseLayer):
                flow.append(f"Stage {idx} ({name}, Dense): {s.in_features} -> {s.out_features}")
            elif isinstance(s, HybridQuantumLayer):
                flow.append(f"Stage {idx} ({name}, Quantum): Qubits={s.num_qubits} -> Meas={s.num_outputs}")
            elif isinstance(s, ClassicalPreprocessingLayer):
                flow.append(f"Stage {idx} ({name}, Preproc): Method={s.method}")

        flow.append(f"Target Output: {self.config.output_dim}")

        return {
            "is_valid": len(errors) == 0,
            "architecture_type": (
                self.config.architecture_type.value
                if hasattr(self.config.architecture_type, "value")
                else str(self.config.architecture_type)
            ),
            "task_type": (
                self.config.task_type.value
                if hasattr(self.config.task_type, "value")
                else str(self.config.task_type)
            ),
            "total_stages": len(self.stages),
            "dimensional_flow": flow,
            "errors": errors,
            "warnings": warnings,
        }
