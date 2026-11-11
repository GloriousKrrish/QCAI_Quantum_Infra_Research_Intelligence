"""
quantum_layers.py - Trainable Quantum Neural Layer Architectures.

Provides configurable quantum layers for hybrid QNN models:
  1. SingleQubitNeuronLayer: Parallel single-qubit quantum neurons.
  2. MultiQubitNeuronLayer: Entangled multi-qubit quantum neuron bank.
  3. HardwareEfficientLayer: Alternating single-qubit rotations & non-local entanglers.
  4. StronglyEntanglingLayer: 3-Euler rotations & range-shifted circular entanglement.
  5. QuantumLayerStack: Configurable composite layer stack.
"""

from __future__ import annotations
from typing import List, Tuple, Dict, Any, Optional
import numpy as np

from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector

from .config import QuantumLayerConfig
from .quantum_neuron import SingleQubitNeuron, MultiQubitNeuron


class BaseQuantumLayer:
    """Abstract interface for trainable quantum neural layers."""

    def __init__(self, num_qubits: int, name: str = "q_layer"):
        self.num_qubits = num_qubits
        self.name = name
        self._num_params = 0
        self._circuit: Optional[QuantumCircuit] = None
        self._param_vector: Optional[ParameterVector] = None

    @property
    def num_parameters(self) -> int:
        return self._num_params

    @property
    def parameter_vector(self) -> ParameterVector:
        if self._param_vector is None:
            raise ValueError("Parameter vector has not been initialized.")
        return self._param_vector

    @property
    def circuit(self) -> QuantumCircuit:
        if self._circuit is None:
            raise ValueError("Circuit has not been constructed.")
        return self._circuit

    def get_entanglement_pairs(self, topology: str, shift: int = 1) -> List[Tuple[int, int]]:
        """Generates 2-qubit CNOT coupling pairs according to topology."""
        n = self.num_qubits
        if n < 2:
            return []

        top = topology.lower()
        if top == "linear":
            return [(i, i + 1) for i in range(n - 1)]
        elif top == "circular":
            pairs = [(i, i + 1) for i in range(n - 1)]
            if n > 2:
                pairs.append((n - 1, 0))
            return pairs
        elif top == "full":
            return [(i, j) for i in range(n) for j in range(i + 1, n)]
        elif top == "shifted":
            # Range-shifted circular entanglement for Strongly Entangling Ansatz
            s = (shift % (n - 1)) + 1 if n > 1 else 1
            return [(i, (i + s) % n) for i in range(n)]
        return [(i, i + 1) for i in range(n - 1)]


class HardwareEfficientLayer(BaseQuantumLayer):
    """
    Hardware-Efficient Quantum Layer (HEA).
    
    Structure:
      For each repeated sub-layer:
        1. Single-qubit parameterized rotations (e.g. Ry, Rz) on all n qubits.
        2. Non-parameterized CNOT entangling gates (linear, circular, or full).
      Final rotation block on all n qubits.
      
    Total Parameters: (num_layers + 1) * num_qubits * len(rotation_gates)
    """

    def __init__(
        self,
        num_qubits: int = 4,
        num_layers: int = 1,
        rotation_gates: Optional[List[str]] = None,
        entanglement: str = "linear",
        name: str = "hea_layer",
    ):
        super().__init__(num_qubits, name)
        self.num_layers = max(1, num_layers)
        self.rotation_gates = [g.lower() for g in (rotation_gates or ["ry", "rz"])]
        self.entanglement = entanglement
        self._num_params = (self.num_layers + 1) * self.num_qubits * len(self.rotation_gates)
        self._param_vector = ParameterVector(f"{name}_θ", self._num_params)
        self._circuit = self._build_circuit()

    def _build_circuit(self) -> QuantumCircuit:
        qc = QuantumCircuit(self.num_qubits, name=self.name)
        n = self.num_qubits
        rot_gates = self.rotation_gates
        p_idx = 0

        for l in range(self.num_layers):
            # Parameterized rotation block
            for q in range(n):
                for rg in rot_gates:
                    if rg == "rx":
                        qc.rx(self._param_vector[p_idx], q)
                    elif rg == "ry":
                        qc.ry(self._param_vector[p_idx], q)
                    elif rg == "rz":
                        qc.rz(self._param_vector[p_idx], q)
                    p_idx += 1

            # Entanglement block
            for c, t in self.get_entanglement_pairs(self.entanglement):
                qc.cx(c, t)

        # Final rotation block
        for q in range(n):
            for rg in rot_gates:
                if rg == "rx":
                    qc.rx(self._param_vector[p_idx], q)
                elif rg == "ry":
                    qc.ry(self._param_vector[p_idx], q)
                elif rg == "rz":
                    qc.rz(self._param_vector[p_idx], q)
                p_idx += 1

        return qc


class StronglyEntanglingLayer(BaseQuantumLayer):
    """
    Strongly Entangling Quantum Layer (SEA).
    
    Structure:
      For each layer l:
        1. Universal Euler rotations (Z-Y-Z or U3) on each qubit (3 parameters per qubit).
        2. Range-shifted circular CNOT entanglement where shift increases per layer.
        
    Total Parameters: 3 * num_qubits * num_layers
    """

    def __init__(
        self,
        num_qubits: int = 4,
        num_layers: int = 1,
        name: str = "sea_layer",
    ):
        super().__init__(num_qubits, name)
        self.num_layers = max(1, num_layers)
        self._num_params = 3 * self.num_qubits * self.num_layers
        self._param_vector = ParameterVector(f"{name}_θ", self._num_params)
        self._circuit = self._build_circuit()

    def _build_circuit(self) -> QuantumCircuit:
        qc = QuantumCircuit(self.num_qubits, name=self.name)
        n = self.num_qubits
        p_idx = 0

        for l in range(self.num_layers):
            # 3 Euler rotations per qubit: Rz(θ1) -> Ry(θ2) -> Rz(θ3)
            for q in range(n):
                qc.rz(self._param_vector[p_idx], q)
                qc.ry(self._param_vector[p_idx + 1], q)
                qc.rz(self._param_vector[p_idx + 2], q)
                p_idx += 3

            # Range-shifted circular entanglement
            shift = (l % max(1, n - 1)) + 1
            for c, t in self.get_entanglement_pairs("shifted", shift=shift):
                qc.cx(c, t)

        return qc


class SingleQubitNeuronLayer(BaseQuantumLayer):
    """
    Parallel Bank of Independent Single-Qubit Quantum Neurons.
    
    Each qubit functions as an autonomous quantum neuron:
      |0> ── [Rz(θ_0)] ── [Ry(θ_1)] ── [Rz(θ_2)] ──
    Total Parameters: 3 * num_qubits
    """

    def __init__(self, num_qubits: int = 4, name: str = "sqn_layer"):
        super().__init__(num_qubits, name)
        self._num_params = 3 * self.num_qubits
        self._param_vector = ParameterVector(f"{name}_θ", self._num_params)
        self._circuit = self._build_circuit()

    def _build_circuit(self) -> QuantumCircuit:
        qc = QuantumCircuit(self.num_qubits, name=self.name)
        p_idx = 0
        for q in range(self.num_qubits):
            qc.rz(self._param_vector[p_idx], q)
            qc.ry(self._param_vector[p_idx + 1], q)
            qc.rz(self._param_vector[p_idx + 2], q)
            p_idx += 3
        return qc


class MultiQubitNeuronLayer(BaseQuantumLayer):
    """
    Multi-Qubit Quantum Neuron Layer with Configurable Coupling.
    
    Applies single-qubit Ry rotations followed by multi-qubit CNOT coupling into
    readout channels.
    Total Parameters: num_qubits
    """

    def __init__(
        self,
        num_qubits: int = 4,
        entanglement: str = "circular",
        name: str = "mqn_layer",
    ):
        super().__init__(num_qubits, name)
        self.entanglement = entanglement
        self._num_params = self.num_qubits
        self._param_vector = ParameterVector(f"{name}_θ", self._num_params)
        self._circuit = self._build_circuit()

    def _build_circuit(self) -> QuantumCircuit:
        qc = QuantumCircuit(self.num_qubits, name=self.name)
        for q in range(self.num_qubits):
            qc.ry(self._param_vector[q], q)
        for c, t in self.get_entanglement_pairs(self.entanglement):
            qc.cx(c, t)
        return qc


class QuantumLayerStack:
    """
    Sequential Composition of Quantum Neural Layers.
    
    Accepts a list of QuantumLayerConfig or builds composite parameterized circuits
    from specified layer configurations.
    """

    def __init__(
        self,
        num_qubits: int,
        layer_configs: Optional[List[QuantumLayerConfig]] = None,
        name: str = "q_stack",
    ):
        self.num_qubits = num_qubits
        self.name = name
        self.configs = layer_configs or [QuantumLayerConfig(num_qubits=num_qubits)]
        self.layers: List[BaseQuantumLayer] = []
        self._build_layers()

    def _build_layers(self) -> None:
        self.layers.clear()
        for idx, cfg in enumerate(self.configs):
            l_type = cfg.layer_type.lower()
            l_name = f"{self.name}_L{idx}"
            if l_type == "hardware_efficient":
                layer = HardwareEfficientLayer(
                    num_qubits=self.num_qubits,
                    num_layers=cfg.num_layers,
                    rotation_gates=cfg.rotation_gates,
                    entanglement=cfg.entanglement,
                    name=l_name,
                )
            elif l_type == "strongly_entangling":
                layer = StronglyEntanglingLayer(
                    num_qubits=self.num_qubits,
                    num_layers=cfg.num_layers,
                    name=l_name,
                )
            elif l_type == "single_qubit_neuron":
                layer = SingleQubitNeuronLayer(
                    num_qubits=self.num_qubits,
                    name=l_name,
                )
            elif l_type == "multi_qubit_neuron":
                layer = MultiQubitNeuronLayer(
                    num_qubits=self.num_qubits,
                    entanglement=cfg.entanglement,
                    name=l_name,
                )
            else:
                # Default to HEA
                layer = HardwareEfficientLayer(
                    num_qubits=self.num_qubits,
                    num_layers=cfg.num_layers,
                    rotation_gates=cfg.rotation_gates,
                    entanglement=cfg.entanglement,
                    name=l_name,
                )
            self.layers.append(layer)

    @property
    def total_parameters(self) -> int:
        return sum(layer.num_parameters for layer in self.layers)

    def assemble_circuit(self) -> Tuple[QuantumCircuit, List[ParameterVector]]:
        """
        Composes all quantum layers into a unified QuantumCircuit.
        Returns composite circuit and list of ParameterVectors.
        """
        qc = QuantumCircuit(self.num_qubits, name=self.name)
        param_vectors = []
        for layer in self.layers:
            qc.compose(layer.circuit, inplace=True)
            param_vectors.append(layer.parameter_vector)
        return qc, param_vectors

