# QUANTUM ESTATE X — QUANTUM STATE & DENSITY MATRIX VISUALIZATION

## 1. STATEVECTOR FORMULATION

For a quantum state $|\psi\rangle$ of $n$ qubits in Hilbert space $\mathcal{H} = (\mathbb{C}^2)^{\otimes n}$:
$$|\psi\rangle = \sum_{x=0}^{2^n - 1} \alpha_x |x\rangle, \quad \sum_{x=0}^{2^n - 1} |\alpha_x|^2 = 1.0$$

Where:
- $\alpha_x = a_x + b_x i \in \mathbb{C}$ is the complex probability amplitude.
- Magnitude: $|\alpha_x| = \sqrt{a_x^2 + b_x^2}$.
- Phase: $\phi_x = \text{atan2}(b_x, a_x) \in [-\pi, \pi]$.
- Probability: $P(x) = |\alpha_x|^2$.

---

## 2. DENSITY OPERATOR & 2D/3D MATRIX

The full density operator is constructed via outer product:
$$\rho = |\psi\rangle \langle\psi|$$
Properties verified mathematically:
1. Hermiticity: $\rho = \rho^\dagger$
2. Unit Trace: $\text{Tr}(\rho) = \sum \rho_{ii} = 1.0$
3. Positive Semi-definiteness: $\lambda_i \ge 0 \quad \forall i$

The Execution Studio exposes both real $\text{Re}(\rho)$ and imaginary $\text{Im}(\rho)$ grids matching the 3D density matrix layout specified in the project requirements.

---

## 3. SINGLE-QUBIT REDUCED STATES & BLOCH SPHERES

For an entangled multi-qubit system, individual qubits do not possess an isolated statevector $|\psi_q\rangle$; they exist as mixed states described by the reduced density operator:
$$\rho_q = \text{Tr}_{\neg q}(\rho)$$
Any $2 \times 2$ single-qubit density matrix can be decomposed in the Pauli basis:
$$\rho_q = \frac{1}{2} \left( I + r_x X + r_y Y + r_z Z \right)$$
Where the Bloch vector components are:
$$r_x = 2 \text{Re}(\rho_{01}), \quad r_y = -2 \text{Im}(\rho_{01}), \quad r_z = \rho_{00} - \rho_{11}$$
The state purity is evaluated as:
$$\gamma = \text{Tr}(\rho_q^2) = \frac{1 + \|\vec{r}\|^2}{2} \in [0.5, 1.0]$$
- $\gamma = 1.0 \implies$ Pure state ($\|\vec{r}\| = 1$, surface of Bloch sphere).
- $0.5 < \gamma < 1.0 \implies$ Partially mixed state due to quantum entanglement with other qubits.
- $\gamma = 0.5 \implies$ Maximally mixed state ($\|\vec{r}\| = 0$, center of Bloch sphere).

