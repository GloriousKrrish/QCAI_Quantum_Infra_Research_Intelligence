# PHASE 05.9 — DATA QUALITY INDEX (DQI) SPECIFICATION
## Mathematical Framework, Subscores, Penalties & Grading Matrix

---

## 1. MOTIVATION & PRINCIPLES

In conventional real-estate software, data quality is either unstated or summarized using subjective "confidence stars" that obscure missing attributes and spatial inaccuracies.

In **QUANTUM ESTATE X**, spatial intelligence directly conditions high-consequence decisions:
- Multi-hundred-crore institutional capital deployment.
- High-precision quantum optimization algorithms (QUBO / QAOA) whose Hamiltonian terms depend on exact transit proximity and land acreage.
- Quantum machine learning classifiers (VQC / QNN / QSVM) sensitive to covariate shifts and missing feature values.

The **Data Quality Index (DQI)** replaces heuristic approximations with a transparent, deterministic composite metric bounded in $[0.0, 1.0]$. Every score is fully deconstructible into 6 orthogonal subscores and an explicit duplicate penalty.

---

## 2. MATHEMATICAL FORMULATION

The composite Data Quality Index is defined as:

$$\text{DQI} = \max\left(0.0, \min\left(1.0, \sum_{i=1}^6 w_i \cdot S_i - P_{\text{duplicate}}\right)\right)$$

Where:
- $S_i \in [0.0, 1.0]$ represents the $i$-th quality subscore.
- $w_i > 0$ represents the normalized weight assigned to the $i$-th dimension, such that $\sum_{i=1}^6 w_i = 1.00$.
- $P_{\text{duplicate}} \ge 0$ represents the deduplication penalty deducted when spatial or identifier collisions are detected.

---

## 3. WEIGHT PROFILE & SUBSCORE TAXONOMY

The default analytical weights are defined in [`config.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/config.py) and evaluated in [`data_quality.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/data_quality.py):

| Index $i$ | Subscore Name | Symbol | Default Weight $w_i$ | Core Evaluation Criterion |
| :---: | :--- | :---: | :---: | :--- |
| 1 | **Coordinate Completeness** | $S_{\text{coord}}$ | **0.25** | Fraction of valid, non-null, non-NaN coordinates within regional geographic envelope. |
| 2 | **Geometry Validity** | $S_{\text{geom}}$ | **0.20** | Topological validity, linear ring auto-closure, absence of collapsed zero-area polygons. |
| 3 | **Attribute Completeness** | $S_{\text{attr}}$ | **0.20** | Completeness ratio across mandatory and optional schema attributes. |
| 4 | **Temporal Currency** | $S_{\text{temp}}$ | **0.15** | Freshness of data based on publication/survey epoch relative to baseline. |
| 5 | **Source Authority** | $S_{\text{src}}$ | **0.10** | Provenance authority tier of the issuing publisher. |
| 6 | **Topological Consistency**| $S_{\text{topo}}$ | **0.10** | RFC 7946 winding consistency (CCW exterior rings, CW interior holes). |

---

## 4. DETAILED SUBSCORE FORMULATIONS

### 4.1. Coordinate Completeness ($S_{\text{coord}}$, Weight: $0.25$)
Evaluates whether coordinates exist and reside strictly within valid geographic coordinate intervals:
$$S_{\text{coord}} = \frac{N_{\text{valid\_coords}}}{N_{\text{total\_coords}}}$$
- A coordinate pair $(\lambda, \phi)$ is valid if and only if:
  $$\lambda \in [-180.0, 180.0], \quad \phi \in [-90.0, 90.0], \quad \lambda \notin \{\text{NaN}, \pm\infty\}, \quad \phi \notin \{\text{NaN}, \pm\infty\}$$
- When regional boundary checking is active (e.g. PMRDA bounds), coordinates falling outside $[18.0^\circ, 19.2^\circ]\text{N} \times [73.3^\circ, 74.5^\circ]\text{E}$ reduce $S_{\text{coord}}$ proportionally.

### 4.2. Geometry Validity ($S_{\text{geom}}$, Weight: $0.20$)
Evaluates polygon topological integrity:
$$S_{\text{geom}} = \frac{1}{N_{\text{features}}} \sum_{j=1}^{N_{\text{features}}} \mathbb{I}(\text{feature}_j \text{ is topologically valid})$$
- For Point geometries: $\mathbb{I} = 1.0$ if coordinates are non-degenerate.
- For Polygon geometries: Requires closed linear rings ($\mathbf{p}_0 = \mathbf{p}_m$), minimum 4 coordinates (3 unique vertices plus closure), and strictly positive metric surface area:
  $$A_{\text{shoelace}} = \frac{1}{2} \left| \sum_{k=0}^{m-1} (x_k y_{k+1} - x_{k+1} y_k) \right| > 0.0$$

### 4.3. Attribute Completeness ($S_{\text{attr}}$, Weight: $0.20$)
Measures property fill rate against mandatory and domain-specific attributes:
$$S_{\text{attr}} = \frac{1}{N_{\text{features}} \cdot |\mathcal{A}|} \sum_{j=1}^{N_{\text{features}}} \sum_{a \in \mathcal{A}} \mathbb{I}(\text{prop}_{j, a} \text{ is not null or whitespace})$$
Where $\mathcal{A}$ includes core fields (`name`, `category`, `source`, `timestamp`) and domain fields (e.g. `levels`, `height_m`, `zoning_code`).

### 4.4. Temporal Currency ($S_{\text{temp}}$, Weight: $0.15$)
Penalizes aged data according to exponential decay:
$$S_{\text{temp}} = \exp\left(-\frac{\Delta t}{\tau}\right)$$
Where $\Delta t = t_{\text{current}} - t_{\text{survey}}$ in months, and $\tau = 36\text{ months}$ (3-year half-life). Data updated within the last 6 months yields $S_{\text{temp}} \ge 0.85$.

### 4.5. Source Authority ($S_{\text{src}}$, Weight: $0.10$)
Directly reflects the issuing body's verified institutional standing:

| Provenance Tier | Multiplier $S_{\text{src}}$ | Description |
| :--- | :---: | :--- |
| `VERIFIED_OFFICIAL` | **1.00** | Statutory government body (PMRDA, MahaMetro, PMC, PCMC, MahaRERA, ISRO). |
| `VERIFIED_OPEN_DATA` | **0.85** | Curated community open data (OpenStreetMap with changeset verification). |
| `COMMERCIAL_LICENSED` | **0.80** | Commercial mapping and satellite providers under verified enterprise license. |
| `ESTIMATED` | **0.40** | Statistically modeled, interpolated, or inferred parameters. |
| `UNVERIFIED_CROWDSOURCED` | **0.30** | Unaudited user submissions or raw public scraping. |

### 4.6. Topological Consistency ($S_{\text{topo}}$, Weight: $0.10$)
Measures compliance with RFC 7946 Section 3.1.6 right-hand rule:
- Exterior linear rings must have Counter-Clockwise (CCW) winding (positive signed area).
- Interior hole rings must have Clockwise (CW) winding (negative signed area).
- Linear rings that require reversal are corrected automatically by [`GeometryValidator`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/geometry_validator.py); uncorrectable self-intersections yield $S_{\text{topo}} = 0.0$.

---

## 5. DEDUPLICATION PENALTY ($P_{\text{duplicate}}$)

Redundant, overlapping, or duplicated features distort spatial density calculations (such as road intersection density and transit station counts).

[`SpatialDeduplicator`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/deduplication.py) detects:
1. **Centroid Proximity**: Coordinates whose centroids round to identical 5-decimal place bins ($\approx 1.1\text{ meters}$).
2. **Identifier Collisions**: Repeated `id` or `osm_id` properties within the same dataset.

The deduplication penalty is calculated as:
$$P_{\text{duplicate}} = \begin{cases} 0.0 & \text{if } \rho_{\text{dup}} = 0.0 \\ 0.25 \cdot \rho_{\text{dup}} & \text{if } 0.0 < \rho_{\text{dup}} \le 0.50 \\ 0.25 & \text{if } \rho_{\text{dup}} > 0.50 \end{cases}$$
Where $\rho_{\text{dup}} = \frac{N_{\text{duplicates}}}{N_{\text{total\_features}}}$.

---

## 6. QUALITY TIERS AND GRADE ASSIGNMENTS

Upon computing the final score, the dataset is classified into an operational quality tier:

| DQI Score Range | Quality Grade | Operational Classification | Downstream System Action |
| :---: | :---: | :--- | :--- |
| **$0.90\text{–}1.00$** | `EXCELLENT` | Institutional Grade | Eligible for high-consequence capital allocation, QAOA, and statutory reporting. |
| **$0.75\text{–}0.89$** | `GOOD` | Commercial Grade | Permitted for feasibility modeling; attributes flagged for minor missing data. |
| **$0.50\text{–}0.74$** | `FAIR` | Indicative Only | Triggers human-in-the-loop review; excluded from automated QUBO formulation. |
| **$< 0.50$** | `POOR` | Rejected / Quarantined | Automatic rejection from production database insertion. |

---

## 7. EMPIRICAL VERIFICATION EVIDENCE

In [`test_data_acquisition.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/backend/tests/test_data_acquisition.py), the DQI evaluator was verified against authentic test fixtures:
- **MahaMetro Pune Phase 1 Dataset**:
  - Valid coordinates: 8 / 8 ($S_{\text{coord}} = 1.0$)
  - Valid geometry: 8 / 8 Points ($S_{\text{geom}} = 1.0$)
  - Complete attributes: 8 / 8 ($S_{\text{attr}} = 1.0$)
  - Source authority: `VERIFIED_OFFICIAL` ($S_{\text{src}} = 1.0$)
  - Duplicate count: 0 ($P_{\text{duplicate}} = 0.0$)
  - **Resulting DQI: $1.00$ (`EXCELLENT`)**.
- **Deliberately Corrupted Duplicate Dataset**:
  - 50% duplicate records injected.
  - Duplicate penalty applied: $P_{\text{duplicate}} = 0.125$.
  - Resulting DQI penalized accurately from $0.988$ down to $0.863$ (`GOOD`), validating penalty mechanics.
