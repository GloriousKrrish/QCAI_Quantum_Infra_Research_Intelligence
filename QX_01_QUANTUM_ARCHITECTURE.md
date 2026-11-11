# QUANTUM ESTATE X — QX-01 QUANTUM ARCHITECTURE SPECIFICATION
## Unified Quantum Optimization Core Architecture & Scientific System Design

**Document Version:** 1.0.0  
**Phase:** QX-01 — Quantum Core Consolidation & Scientific Audit  
**Date:** November 2026  
**Status:** IMPLEMENTED & VERIFIED  
**Classification:** Research, Simulation & Decision-Support Core  

---

## 1. Executive Summary & Strategic Directive

QUANTUM ESTATE X has formally transitioned to a **Quantum-First Architecture**. The central product is an open, modular, mathematically rigorous quantum optimization and simulation platform tailored to urban planning, infrastructure allocation, real estate portfolio selection, and construction scheduling.

Existing Phases 01 through 07.6 constitute the domain intelligence, geospatial digital twin, and regulatory/feasibility foundations. Phase QX-01 consolidates the quantum optimization capabilities into a unified, isolated, and standardized engine directory:

`backend/app/engines/quantum_core/`

### Architectural Pillars
1. **Mathematical Rigor & Zero Approximation in Compilers:** Explicit, verifiable closed-form mappings between constrained integer programming, unconstrained binary quadratic models (QUBO), and Ising spin Hamiltonians.
2. **Dual-Paradigm Quantum Execution:** Unified support for both Quantum Approximate Optimization Algorithm (QAOA) and Variational Quantum Eigensolver (VQE) targeting combinatorial optimization.
3. **Decoupled Independent Validation:** A dedicated Solution Validator that evaluates solutions strictly against raw problem constraints and computes exact energy equivalence across mathematical models.
4. **Fair Classical Baselines:** Simultaneous execution of exact (Brute Force, SciPy HiGHS MILP) and heuristic (Metropolis Simulated Annealing, Greedy 1-bit Descent) classical solvers on identical problem instances.
5. **Zero Paid Dependencies & Scientific Transparency:** Exclusive execution on local classical CPU simulators (Qiskit Aer) with full disclosure; zero cloud subscription barriers; strict prohibition of unverified "quantum supremacy" claims.

---

## 2. High-Level Component Topology

```
+-------------------------------------------------------------------------------------------------+
|                                    DOMAIN INTELLIGENCE LAYERS                                   |
| (Land Banking, Facility Location, Portfolio Optimization, Construction Sequencing, Cashflow)   |
+-------------------------------------------------------------------------------------------------+
                                                │
                                                ▼
+─────────────────────────────────────────────────────────────────────────────────────────────────+
|                         QUANTUM OPTIMIZATION CORE (backend/app/engines/quantum_core)            |
|                                                                                                 |
|  1. ProblemDefinitionEngine ──▶ 2. MathematicalFormulationEngine ──▶ 3. QUBOCompiler            |
|     (Variables, Register)         (Objective, Constraints, Penalties)    (Slack, Negation)      |
|                                                                                │                |
|                                                                                ▼                |
|  5. QuantumCircuitBuilder  ◀──────────────────────────────────────── 4. IsingCompiler           |
|     (QAOA / VQE Ansatzes)                                                 (SparsePauliOp, Shift)|
|            │                                                                   │                |
|            ├──────────────────────────┐                                        │                |
|            ▼                          ▼                                        ▼                |
|  6. QAOAExecutionEngine      7. VQEExecutionEngine                   8. ClassicalSolverEngine   |
|     (Depth p, Statevector)     (Ansatz, Optimizers)                     (Brute, HiGHS, SA, Grd) |
|            │                          │                                        │                |
|            └──────────────────────────┼────────────────────────────────────────┘                |
|                                       ▼                                                         |
|                       9. IndependentSolutionValidator                                           |
|                          (Feasibility, Energy Equivalence, Optimality Gap)                      |
|                                       │                                                         |
|                                       ▼                                                         |
|                         10. BenchmarkingEngine                                                  |
|                             (Statistical Comparisons, Approximation Ratios)                     |
|                                       │                                                         |
|                                       ▼                                                         |
|                         11. ExperimentRegistry                                                  |
|                             (SHA-256 Fingerprint, Provenance Ledger)                            |
+─────────────────────────────────────────────────────────────────────────────────────────────────+
                                                │
                                                ▼
+─────────────────────────────────────────────────────────────────────────────────────────────────+
|                      REST API GATEWAY & SCIENTIFIC RESEARCH LAB                                 |
|                   (/api/quantum-core/*  &  Future QX-02 Quantum UI)                             |
+─────────────────────────────────────────────────────────────────────────────────────────────────+
```

---

## 3. Subsystem Specifications

### 3.1 Problem Definition & Mathematical Formulation Engines (`problem_interface.py`)
- **`BinaryDecisionVariable`**: Encapsulates binary variable semantics, integer identifier, string label, metadata (domain category, unit cost, parcel ID), and lower/upper bounds $[0, 1]$.
- **`DecisionVariableRegister`**: Manages variable allocation, name-to-index resolution, dimensional validation, and contiguous indexing.
- **`LinearConstraint`**: Represents algebraic constraints $\sum_{i} a_{ki} x_i \diamond b_k$ where $\diamond \in \{==, \le, \ge\}$. Automatically handles normalization into canonical form $\sum a_i x_i \le b$.
- **`OptimizationProblemDefinition`**: Unified container holding the register, linear objective coefficients $c_i$, quadratic interactions $Q_{ij}$, list of constraints, sense (`minimize` or `maximize`), and human-readable metadata.
- **Penalty Scaling Formulation**: Implements safe penalty calibration guaranteeing constraint satisfaction:
  $$P_k > \max_{x \in \{0,1\}^n} |f(x) - f(x')|$$
  Ensuring any constraint violation incurs an objective penalty strictly greater than the maximum achievable gain from violating the constraint.

### 3.2 QUBO Compiler (`qubo_compiler.py`)
Transforms a constrained optimization problem into an unconstrained binary quadratic program:
$$\min_{x \in \{0, 1\}^N} x^T Q x + c$$
1. **Objective Conversion**: For maximization problems, negates linear and quadratic terms: $\min -f(x)$.
2. **Slack Variable Binary Expansion**: For each inequality constraint $\sum_{i=1}^n a_i x_i \le b$:
   - Maximum slack is $S_{max} = b - \min_{x} \sum a_i x_i$.
   - Expanded in powers of 2 using $K = \lceil \log_2(S_{max} + 1) \rceil$ binary slack variables:
     $$\sum_{i=1}^n a_i x_i + \sum_{k=0}^{K-2} 2^k s_k + \left(S_{max} - \sum_{k=0}^{K-2} 2^k\right) s_{K-1} = b$$
   - Slack variables are appended as auxiliary qubits in the variable register.
3. **Penalty Synthesis**: Squared penalty $(g_k(x) - b_k)^2$ is algebraically expanded into quadratic cross-terms $2 g_{ki} g_{kj} x_i x_j$ and linear diagonal terms $g_{ki}^2 x_i$.
4. **Canonicalization**: The resulting matrix is canonicalized into upper-triangular or symmetric form:
   $$Q_{sym} = \frac{Q + Q^T}{2}$$

### 3.3 Ising Hamiltonian Compiler (`ising_compiler.py`)
Transforms the binary variables $x_i \in \{0, 1\}$ into quantum spin observables $z_i \in \{-1, +1\}$ via the mapping:
$$x_i = \frac{1 - z_i}{2}$$
The resulting Ising spin Hamiltonian is:
$$H_{Ising}(z) = \sum_{i < j} J_{ij} Z_i Z_j + \sum_i h_i Z_i + C_0 \mathbb{I}$$
Where:
$$J_{ij} = \frac{1}{4} Q_{ij}$$
$$h_i = -\frac{1}{2} Q_{ii} - \frac{1}{4} \sum_{j \ne i} Q_{ij}$$
$$C_0 = c + \frac{1}{2} \sum_i Q_{ii} + \frac{1}{4} \sum_{i < j} Q_{ij}$$
- **`SparsePauliOp` Synthesis**: Constructs the operator using Qiskit's native Pauli string representation (`"IIZI"`, `"ZIIZ"`), strictly adhering to Qiskit's little-endian qubit indexing (qubit 0 rightmost).
- **Equivalence Verification**: Evaluates all $2^n$ bitstrings for $n \le 12$ to ensure $|E_{QUBO}(x) - E_{Ising}(z)| \le 10^{-10}$.

### 3.4 Quantum Circuit Builder (`circuit_builder.py`)
Constructs parameterized quantum circuits for both QAOA and VQE:
- **QAOA Circuits**:
  - Initializes equal superposition state $|\psi_0\rangle = H^{\otimes n} |0\rangle^{\otimes n}$.
  - Alternates $p$ layers of problem Hamiltonian evolution $U(H_C, \gamma) = e^{-i \gamma H_C}$ (implemented via parameterized $R_{ZZ}(\theta)$ rotations) and mixer evolution $U(H_M, \beta) = e^{-i \beta H_M}$ (implemented via parameterized $R_X(2\beta)$ gates).
- **VQE Circuits**:
  - Supports `real_amplitudes` (alternating $R_Y$ single-qubit rotations with linear, full, or circular CX entanglement).
  - Supports `efficient_su2` (universal $R_Y(\theta) - R_Z(\phi)$ rotations with parameterized entanglement).

### 3.5 QAOA Execution Engine (`qaoa_engine.py`)
- Executes variational parameter optimization over $(\boldsymbol{\gamma}, \boldsymbol{\beta}) \in [0, 2\pi]^p \times [0, \pi]^p$.
- **Simulation Modes**:
  - `statevector`: Exact analytical expectation $\langle \psi(\boldsymbol{\gamma}, \boldsymbol{\beta}) | H_C | \psi(\boldsymbol{\gamma}, \boldsymbol{\beta}) \rangle$ via Qiskit Aer statevector simulator.
  - `shots`: Statistical sampling mode (1024 to 8192 shots) simulating real quantum hardware shot noise.
- **Classical Optimizers**: COBYLA, SLSQP, Nelder-Mead with configurable convergence tolerances and step sizes.
- **Endianness Decoding**: Inverts Qiskit raw measurement bitstrings (`bstr[::-1]`) to maintain 1:1 variable alignment with decision variable indices.

### 3.6 VQE Execution Engine (`vqe_engine.py`)
- Provides the dedicated ground-state solver for combinatorial Ising Hamiltonians.
- Evaluates expectation value $\langle \psi(\boldsymbol{\theta}) | H | \psi(\boldsymbol{\theta}) \rangle$ efficiently by projecting computational basis probabilities onto pre-calculated QUBO diagonal energies:
  $$\langle H \rangle = \sum_{x \in \{0, 1\}^n} |\langle x | \psi(\boldsymbol{\theta}) \rangle|^2 E_{QUBO}(x)$$
- Tracks full parameter trajectory, objective value convergence, and final measurement probability distribution.

### 3.7 Classical Solver Engine (`classical_engine.py`)
Solves the exact same QUBO formulation using 4 distinct classical paradigms to provide gold-standard baselines:
1. **Exact Brute Force**: Enumerates all $2^n$ states for $n \le 18$, guaranteeing the mathematically exact global optimum.
2. **SciPy HiGHS MILP**: Formulates the binary quadratic objective into a mixed-integer linear program using McCormick relaxation envelopes for quadratic products $w_{ij} = x_i x_j$:
   $$w_{ij} \le x_i, \quad w_{ij} \le x_j, \quad w_{ij} \ge x_i + x_j - 1, \quad w_{ij} \ge 0$$
3. **Metropolis Simulated Annealing**: Stochastic thermal relaxation with exponential temperature cooling schedule $T_{k+1} = \alpha T_k$.
4. **Greedy Local Search**: Deterministic 1-bit flip descent reaching the nearest local basin of attraction.

### 3.8 Independent Solution Validator (`solution_validator.py`)
A strictly decoupled validator that receives any candidate bitstring $x \in \{0, 1\}^n$:
- Evaluates feasibility against original constraints: computes LHS, checks violation $\max(0, \text{LHS} - b)$.
- Calculates original objective value without penalty bias.
- Evaluates energy on QUBO matrix: $E_{QUBO} = x^T Q x + c$.
- Evaluates energy on Ising Hamiltonian: $E_{Ising} = \sum J_{ij} z_i z_j + \sum h_i z_i + C_0$.
- Checks mathematical equivalence: $|E_{QUBO} - E_{Ising}| \le 10^{-6}$.
- Computes optimality gap against exact ground state:
  $$\Delta = \frac{E - E_{opt}}{|E_{opt}| + \epsilon}$$

### 3.9 Benchmarking Engine (`benchmarking_engine.py`)
- Runs multi-solver comparison on identical problem definitions.
- Supports multi-seed runs with statistical aggregation (mean, standard deviation, best, worst).
- Computes shift-invariant normalized approximation ratio:
  $$R_{approx} = \frac{E_{worst} - E_{solver}}{E_{worst} - E_{optimal}}$$
- Generates structured Markdown and JSON comparison summaries.

### 3.10 Experiment Registry & Reproducibility Ledger (`experiment_registry.py`)
- Tracks all execution runs with cryptographic provenance.
- Generates deterministic 64-character SHA-256 fingerprint from:
  $$\text{Hash}(\text{Problem Definition} \,\|\, Q \text{-Matrix} \,\|\, \text{Config} \,\|\, \text{Seed})$$
- Provides audit-grade experiment export and recall.

---

## 4. REST API Routing Architecture

Mounted at `/api/quantum-core/*` in `backend/app/api/routes_quantum_core.py`:

| Endpoint | Method | Input Schema | Output Schema | Description |
|---|---|---|---|---|
| `/health` | GET | None | `HealthStatus` | Subsystem status, Qiskit version, Aer availability. |
| `/problems/define` | POST | `ProblemDefinitionRequest` | `ProblemDefinitionResponse` | Registers and validates an optimization problem. |
| `/qubo/compile` | POST | `ProblemDefinitionRequest` | `QUBOCompilationResponse` | Compiles problem to QUBO matrix with slack variables. |
| `/solve/qaoa` | POST | `SolveQAOARequest` | `SolverResult` | Solves QUBO via QAOA circuit simulation. |
| `/solve/vqe` | POST | `SolveVQERequest` | `SolverResult` | Solves Ising ground state via VQE simulation. |
| `/solve/classical` | POST | `SolveClassicalRequest` | `SolverResult` | Solves QUBO via classical solver (Brute Force, HiGHS, SA, Greedy). |
| `/benchmark` | POST | `BenchmarkRequest` | `BenchmarkSummary` | Runs head-to-head multi-solver benchmark. |
| `/solutions/validate` | POST | `ValidateSolutionRequest`| `IndependentValidationResult`| Decoupled validation of candidate bitstrings. |
| `/experiments` | GET | `limit: int` | `List[ExperimentRecord]`| Lists registered experiment records. |
| `/reports/{id}/markdown` | GET | `experiment_id: str` | `PlainTextResponse` | Exports markdown experiment certificate. |

---

## 5. Architectural Verification & Conclusion

The Quantum Optimization Core architecture establishes an uncompromising foundation for quantum research applied to infrastructure and real estate. All 11 core components have been implemented, tested, and validated with zero regressions across the codebase.

