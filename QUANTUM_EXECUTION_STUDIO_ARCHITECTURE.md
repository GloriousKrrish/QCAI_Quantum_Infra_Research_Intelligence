# QUANTUM ESTATE X — QUANTUM EXECUTION STUDIO
# SYSTEM ARCHITECTURE & INTEGRATION SPECIFICATION (QX-02)

## 1. ARCHITECTURAL OVERVIEW

The Quantum Execution Studio represents the core scientific engine of QUANTUM ESTATE X. It establishes an authentic, transparent bridge between high-level real estate/infrastructure decision problems and low-level quantum circuit simulation on Qiskit Aer.

```mermaid
flowchart TD
    subgraph Domain["1. Real-World Domain Problem"]
        LP["Pune Land Portfolio (8 Parcels)"]
        FL["PMRDA Infrastructure & EV Hubs"]
        CE["Construction Equipment Scheduling"]
        FC["Logistics Freight Corridors"]
        MG["Smart City Microgrid Dispatch"]
    end

    subgraph Compiler["2. Mathematical Compilation Layer"]
        OBJ["Objective Formulation (Returns - Penalties)"]
        QUBO["QUBO Matrix Compiler (Q_ij)"]
        ISING["Ising Hamiltonian (h_i Z_i + J_ij Z_i Z_j + C_0 I)"]
    end

    subgraph QuantumCore["3. Quantum Synthesis & Simulation Core"]
        CIRCUIT["QAOA/VQE Parameterized Circuit Builder"]
        TRANSPILER["Qiskit Transpiler (Target Basis: u, cx)"]
        AER_SIM["Qiskit AerSimulator (C++ Local CPU)"]
        NOISE_ENGINE["Noise Model Engine (Depolarizing, Readout, Thermal)"]
    end

    subgraph StudioFrontend["4. Quantum Execution Studio UI"]
        C1["1. Circuit Explorer (Wires, Gates, QASM, Transpilation)"]
        C2["2. State Explorer (Amplitudes, 2D/3D Density Matrix, Bloch)"]
        C3["3. Execution Monitor (7 Stages, Iteration Convergence)"]
        C4["4. Measurement Explorer (Probabilities Histogram, Raw Export)"]
        C5["5. Hamiltonian Explorer (QUBO Heatmap, Pauli String)"]
        C6["6. Noise Laboratory (Side-by-Side Ideal vs Noisy, TVD)"]
        C7["7. Experiment History (SHA-256 Ledger, Scientific Reports)"]
    end

    Domain --> Compiler
    Compiler --> QuantumCore
    QuantumCore --> StudioFrontend
```

---

## 2. COMPONENT RESPONSIBILITIES

### 2.1 Problem Compilation Layer
- **`problem_interface.py`**: Declares decision variables, linear objectives, and constraints.
- **`qubo_compiler.py`**: Converts linear inequalities into slack variables and quadratic penalty matrices ($Q_{ij}$).
- **`ising_compiler.py`**: Applies transformation $x_i = \frac{1 - Z_i}{2}$ to compile QUBO into a Pauli Ising spin Hamiltonian.

### 2.2 Quantum Synthesis & Execution Engine
- **`circuit_builder.py`**: Constructs depth-$p$ alternating cost and mixer unitary circuits.
- **`execution_studio_engine.py`**: Deconstructs circuits into wires and instructions, evaluates exact statevectors, computes single-qubit Bloch vectors, and drives scipy optimization loops.
- **`noise_models.py`**: Constructs Kraus error channels and measurement error matrices on Qiskit Aer.

### 2.3 Studio Frontend Subsystems
1. **Circuit Explorer (`CircuitExplorer.tsx`)**:
   Interactive SVG wire canvas with gate symbols, control-target links, parameter readouts, OpenQASM 2.0 export, ASCII diagrams, and hardware basis transpilation toggle.
2. **State Explorer (`StateExplorer.tsx`)**:
   Complex amplitude table, 2D/3D density operator matrix $\rho = |\psi\rangle\langle\psi|$, single-qubit Bloch spheres with $(x, y, z)$ coordinates and $(\theta, \phi)$ spherical angles, and purity classification.
3. **Execution Monitor (`ExecutionMonitor.tsx`)**:
   Step-by-step classical-quantum optimizer convergence line chart and 7-stage execution checklist.
4. **Measurement Explorer (`MeasurementExplorer.tsx`)**:
   Projective measurement distribution bar chart, best feasible outcome, feasibility percentage, and CSV/JSON export.
5. **Hamiltonian Explorer (`HamiltonianExplorer.tsx`)**:
   Interactive QUBO matrix heatmap, Ising coefficients, formatted Pauli operator string, and exact ground-state reference comparison.
6. **Noise Laboratory (`NoiseLaboratory.tsx`)**:
   Configurable noise channel selector, 3-way comparative distribution (Ideal vs Noisy Aer), Total Variation Distance (TVD), and fidelity analysis.
7. **Experiment History (`ExperimentHistory.tsx`)**:
   Immutable reproducibility ledger table with SHA-256 fingerprints and scientific markdown report modal.

