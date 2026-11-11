# QUANTUM ESTATE X — QUANTUM CIRCUIT SIMULATION & TRANSPILATION

## 1. QAOA CIRCUIT SYNTHESIS

For an Ising Hamiltonian:
$$H_C = \sum_{i} h_i Z_i + \sum_{(i,j)} J_{ij} Z_i Z_j + C_0 I$$
and mixer Hamiltonian:
$$H_B = \sum_{i} X_i$$

The depth-$p$ QAOA quantum circuit is constructed systematically:
1. **Initial Superposition State:**
   $$|\psi_0\rangle = H^{\otimes n} |0\rangle^{\otimes n} = \frac{1}{\sqrt{2^n}} \sum_{x \in \{0, 1\}^n} |x\rangle$$
2. **Alternating Unitary Layers ($k = 1, \dots, p$):**
   - Cost Unitary $U(C, \gamma_k) = e^{-i \gamma_k H_C}$:
     - Two-qubit ZZ interactions: implemented via $R_{ZZ}(2 \gamma_k J_{ij})$ between interacting qubits $i$ and $j$.
     - Single-qubit Z fields: implemented via $R_Z(2 \gamma_k h_i)$ on qubit $i$.
   - Mixer Unitary $U(B, \beta_k) = e^{-i \beta_k H_B}$:
     - Implemented via $R_X(2 \beta_k)$ on every qubit $i$.
3. **Measurement Register:**
   Measurement operators $\mathcal{M}$ project each qubit onto classical bit register `meas`.

---

## 2. TRANSPILATION TO HARDWARE BASIS GATES

Physical quantum architectures do not natively implement arbitrary $R_{ZZ}(\theta)$ gates. The Execution Studio transpiler decomposes logical QAOA gates into native physical basis sets:
- **Universal Basis:** $\{U(\theta, \phi, \lambda), CX\}$
- **Superconducting Transmon Basis:** $\{R_X, R_Z, CZ\}$

For example, a two-qubit $R_{ZZ}(\theta)$ gate is transpiled to:
```
q_i: ──■─────────────────────■──
       │                     │  
q_j: ─X─ U(0, 0, θ) ─────────X──
```
The Studio displays both the logical circuit and the transpiled circuit with depth and gate counts side by side.

