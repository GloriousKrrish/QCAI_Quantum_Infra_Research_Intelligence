"""
Schemas for Quantum Execution Studio.

Defines Pydantic request and response models for:
- Circuit deconstruction and inspection (wires, gates, transpiled basis)
- Quantum state extraction (statevector, density matrix, Bloch vectors)
- Optimizer convergence trajectory and execution stages
- Measurement outcome distributions and raw counts export
- Hamiltonian representations (QUBO, Ising, Pauli)
- Noise channels and side-by-side comparison
- Industry problem presets
- Experiment persistence
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class CircuitGateInstruction(BaseModel):
    step: int
    gate: str
    display_name: str
    qubits: List[int]
    clbits: List[int] = Field(default_factory=list)
    controls: List[int] = Field(default_factory=list)
    targets: List[int] = Field(default_factory=list)
    params: List[float] = Field(default_factory=list)
    is_controlled: bool = False
    description: Optional[str] = None


class QubitWireInfo(BaseModel):
    id: int
    label: str
    initial_state: str = "|0⟩"


class ClassicalBitWireInfo(BaseModel):
    id: int
    label: str


class TranspiledCircuitInfo(BaseModel):
    basis_gates: List[str]
    depth: int
    total_gates: int
    two_qubit_gates: int
    gate_counts: Dict[str, int]
    instructions: List[CircuitGateInstruction]
    ascii_diagram: str
    qasm: str


class DeconstructedCircuitSchema(BaseModel):
    num_qubits: int
    num_clbits: int
    qubit_wires: List[QubitWireInfo]
    clbit_wires: List[ClassicalBitWireInfo]
    instructions: List[CircuitGateInstruction]
    depth: int
    total_gates: int
    two_qubit_gates: int
    gate_counts: Dict[str, int]
    qasm: str
    ascii_diagram: str
    transpiled: Optional[TranspiledCircuitInfo] = None


class ComplexAmplitudeSchema(BaseModel):
    index: int
    bitstring: str
    ket: str
    real: float
    imag: float
    magnitude: float
    probability: float
    phase_rad: float
    phase_deg: float


class ReducedQubitStateSchema(BaseModel):
    qubit_index: int
    bloch_vector: Dict[str, float]  # x, y, z, length
    spherical_coords: Dict[str, float]  # theta_rad, phi_rad
    purity: float
    state_classification: str  # PURE, MIXED, MAXIMALLY_MIXED
    description: str
    prob_0: float
    prob_1: float
    density_matrix: List[List[Dict[str, float]]]  # 2x2 complex


class QuantumStateSchema(BaseModel):
    is_statevector_computed: bool
    qubit_count: int
    total_dimension: int
    statevector_skipped_reason: Optional[str] = None
    amplitudes: List[ComplexAmplitudeSchema] = Field(default_factory=list)
    top_states: List[ComplexAmplitudeSchema] = Field(default_factory=list)
    full_density_matrix_real: Optional[List[List[float]]] = None
    full_density_matrix_imag: Optional[List[List[float]]] = None
    reduced_states: List[ReducedQubitStateSchema] = Field(default_factory=list)
    von_neumann_entropy: Optional[float] = None
    entanglement_concurrence: Optional[float] = None


class ExecutionStageRecord(BaseModel):
    stage_id: int
    name: str
    description: str
    status: str  # COMPLETED, SKIPPED, IN_PROGRESS
    elapsed_ms: float
    timestamp: str


class OptimizerIterationStep(BaseModel):
    iteration: int
    parameters: List[float]
    parameter_labels: List[str]
    energy: float
    best_energy_so_far: float
    runtime_ms: float


class ExecutionMonitorSchema(BaseModel):
    execution_id: str
    algorithm: str
    backend: str
    shots: int
    num_qubits: int
    circuit_depth: int
    status: str
    total_runtime_ms: float
    stages: List[ExecutionStageRecord]
    iterations_history: List[OptimizerIterationStep] = Field(default_factory=list)
    final_objective: float
    best_bitstring: str


class MeasurementOutcomeEntry(BaseModel):
    bitstring: str
    count: int
    probability: float
    energy: float
    is_feasible: bool
    rank: int


class MeasurementAnalysisSchema(BaseModel):
    total_shots: int
    unique_outcomes: int
    most_frequent_outcome: str
    most_frequent_probability: float
    best_measured_outcome: str
    best_measured_energy: float
    best_feasible_outcome: Optional[str] = None
    best_feasible_energy: Optional[float] = None
    feasibility_percentage: float
    infeasible_percentage: float
    ground_state_probability: Optional[float] = None
    distribution: List[MeasurementOutcomeEntry]
    raw_counts: Dict[str, int]


class HamiltonianTermSchema(BaseModel):
    variables: List[str]
    qubits: List[int]
    coefficient: float
    pauli_type: str  # Z, ZZ, OFFSET


class HamiltonianExplorerSchema(BaseModel):
    num_variables: int
    variable_names: List[str]
    qubo_matrix: Dict[str, float]
    ising_linear_terms: Dict[str, float]
    ising_quadratic_terms: Dict[str, float]
    ising_offset: float
    pauli_string: str
    expected_energy: float
    ground_state_energy_exact: Optional[float] = None
    optimality_gap: Optional[float] = None
    energy_history: List[float] = Field(default_factory=list)


class NoiseChannelConfig(BaseModel):
    noise_type: str = Field(default="depolarizing", description="depolarizing, bit_flip, phase_flip, readout_error, thermal_relaxation")
    error_probability: float = Field(default=0.03, ge=0.0, le=0.5)
    readout_error_rate: float = Field(default=0.02, ge=0.0, le=0.3)
    t1_ns: float = Field(default=50000.0, ge=100.0)
    t2_ns: float = Field(default=30000.0, ge=50.0)
    gate_time_ns: float = Field(default=50.0, ge=1.0)


class NoiseComparisonDistributionItem(BaseModel):
    bitstring: str
    ideal_statevector_prob: Optional[float] = None
    ideal_shot_prob: float
    noisy_shot_prob: float
    ideal_counts: int
    noisy_counts: int


class NoiseLaboratorySchema(BaseModel):
    noise_model_description: str
    noise_config: NoiseChannelConfig
    total_variation_distance: float
    quantum_fidelity: float
    purity_loss_percentage: float
    ground_state_prob_ideal: Optional[float] = None
    ground_state_prob_noisy: Optional[float] = None
    side_by_side_distribution: List[NoiseComparisonDistributionItem]
    hardware_disclaimer: str


class IndustryProblemPresetSchema(BaseModel):
    preset_id: str
    title: str
    domain: str
    description: str
    num_variables: int
    default_parameters: Dict[str, Any]
    business_context: Dict[str, Any]


class QuantumStudioExecutionRequest(BaseModel):
    problem_type: str = Field(
        default="industry_preset",
        description="'industry_preset', 'custom_qubo', 'circuit_experiment', 'vqe_ansatz'"
    )
    preset_id: Optional[str] = Field(default="pune_land_portfolio")
    algorithm: str = Field(default="QAOA", description="'QAOA', 'VQE', 'CIRCUIT'")
    qaoa_depth_p: int = Field(default=2, ge=1, le=5)
    vqe_ansatz: str = Field(default="RealAmplitudes", description="'RealAmplitudes', 'EfficientSU2', 'TwoLocal'")
    vqe_reps: int = Field(default=1, ge=1, le=4)
    shots: int = Field(default=2048, ge=100, le=8192)
    optimizer: str = Field(default="COBYLA", description="'COBYLA', 'SLSQP', 'Nelder-Mead'")
    maxiter: int = Field(default=40, ge=5, le=100)
    seed: Optional[int] = Field(default=42)
    noise_config: Optional[NoiseChannelConfig] = None
    enable_noise_comparison: bool = Field(default=True)
    custom_circuit_ops: Optional[List[Dict[str, Any]]] = None
    custom_qubo_matrix: Optional[Dict[str, float]] = None
    transpile_basis: Optional[List[str]] = Field(default=["u", "cx"])
    num_qubits: Optional[int] = Field(default=None, ge=1, le=12)
    num_clbits: Optional[int] = Field(default=None, ge=0, le=12)


class QuantumStudioExecutionResponse(BaseModel):
    execution_id: str
    problem_name: str
    domain_label: str
    timestamp: str
    reproducibility_hash: str
    circuit_explorer: DeconstructedCircuitSchema
    state_explorer: QuantumStateSchema
    execution_monitor: ExecutionMonitorSchema
    measurement_explorer: MeasurementAnalysisSchema
    hamiltonian_explorer: HamiltonianExplorerSchema
    noise_laboratory: Optional[NoiseLaboratorySchema] = None
    business_solution: Optional[Dict[str, Any]] = None
    system_environment: Dict[str, str]
