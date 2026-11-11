# QUANTUM ESTATE X — QUANTUM EXECUTION MONITOR & OPTIMIZER CONVERGENCE

## 1. HYBRID OPTIMIZATION ARCHITECTURE

Variational quantum algorithms (QAOA and VQE) employ a hybrid quantum-classical loop:
1. The classical optimizer initializes variational parameters $\vec{\theta} = (\vec{\gamma}, \vec{\beta})$.
2. The quantum simulator binds parameters to the ansatz circuit and evaluates the energy expectation value:
   $$\langle H \rangle = \langle \psi(\vec{\theta}) | H | \psi(\vec{\theta}) \rangle$$
3. The classical optimizer (COBYLA, SLSQP, or Nelder-Mead) updates $\vec{\theta}$ to minimize $\langle H \rangle$.
4. The process repeats until convergence criteria or `maxiter` are satisfied.

```mermaid
sequenceDiagram
    participant Classical as Classical Optimizer (scipy.minimize)
    participant Engine as Studio Execution Engine
    participant Aer as Qiskit Aer Simulator (CPU)
    participant Monitor as Execution Monitor UI

    Classical->>Engine: Propose Parameters (gamma_k, beta_k)
    Engine->>Aer: Bind & Execute Parameterized Circuit
    Aer-->>Engine: Return Statevector / Shots Counts
    Engine->>Engine: Compute Energy Expectation <H>
    Engine->>Monitor: Log Iteration (params, <H>, elapsed_ms)
    Engine-->>Classical: Return Energy Scalar
```

---

## 2. REPRODUCIBLE EVENT TRACKING

The Execution Monitor records only authentic computational events:
- **`iteration`**: Sequential optimizer step counter.
- **`parameters`**: Vector of active rotation angles.
- **`energy`**: Energy expectation value evaluated on the quantum state.
- **`best_energy_so_far`**: Running monotonically non-increasing minimum.
- **`runtime_ms`**: True execution time in milliseconds for each iteration step.
- Zero fake progress bars or artificial animation delays are used.

