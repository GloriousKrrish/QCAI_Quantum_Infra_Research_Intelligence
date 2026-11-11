# QUANTUM ESTATE X — QUANTUM NOISE SIMULATION & HARDWARE REALISM

## 1. NOISE CHANNEL MATHEMATICAL FORMULATIONS

The Execution Studio simulates realistic physical noise channels via Qiskit Aer:

### 1.1 Depolarizing Channel
A single-qubit depolarizing channel with error probability $p$ acts on density matrix $\rho$ as:
$$\mathcal{E}(\rho) = (1 - p)\rho + \frac{p}{3} (X\rho X + Y\rho Y + Z\rho Z) = (1 - \frac{4}{3}p)\rho + \frac{4}{3}p \frac{I}{2}$$
For two-qubit entangling gates ($CX$, $R_{ZZ}$), a two-qubit depolarizing error with parameter $1.5p$ is applied.

### 1.2 Readout (Measurement) Error
Readout infidelity is modeled via an asymmetric confusion matrix $\Pi$:
$$\Pi = \begin{pmatrix} P(0|0) & P(0|1) \\ P(1|0) & P(1|1) \end{pmatrix} = \begin{pmatrix} 1 - p_{\text{read}} & p_{\text{read}} \\ p_{\text{read}} & 1 - p_{\text{read}} \end{pmatrix}$$
Where $p_{\text{read}}$ represents the probability that state $|0\rangle$ is mistakenly assigned to $|1\rangle$ or vice versa.

### 1.3 Pauli Bit-Flip and Phase-Flip Channels
- **Bit-Flip Channel:** $\mathcal{E}_{\text{BF}}(\rho) = (1 - p)\rho + p X\rho X$
- **Phase-Flip Channel:** $\mathcal{E}_{\text{PF}}(\rho) = (1 - p)\rho + p Z\rho Z$

---

## 2. COMPARISON METRICS

1. **Total Variation Distance (TVD):**
   $$\text{TVD}(P_{\text{ideal}}, P_{\text{noisy}}) = \frac{1}{2} \sum_{x \in \{0, 1\}^n} |P_{\text{ideal}}(x) - P_{\text{noisy}}(x)| \in [0, 1]$$
   Measures the total statistical divergence between ideal and noisy projective distributions.

2. **Classical Bhattacharyya Overlap (Fidelity):**
   $$F(P_{\text{ideal}}, P_{\text{noisy}}) = \sum_{x \in \{0, 1\}^n} \sqrt{P_{\text{ideal}}(x) \cdot P_{\text{noisy}}(x)} \in [0, 1]$$

3. **Purity Loss Percentage:**
   $$\Delta \gamma = (1 - F) \times 100\%$$

---

## 3. HARDWARE REALISM BOUNDARIES

Local CPU Aer simulation accurately models mathematical Kraus channels and error trends, but is not physically equivalent to cryogenic superconducting processors subject to non-Markovian noise, spectator qubit crosstalk, or frequency collision drift.

