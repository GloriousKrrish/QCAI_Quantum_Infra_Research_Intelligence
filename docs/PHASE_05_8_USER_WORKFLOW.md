# PHASE 05.8 — USER OPERATIONAL WORKFLOW & COMMAND CENTER GUIDE

## 1. ACCESSING THE COMMAND CENTER

1. Start the platform daemons:
   - Frontend: `http://localhost:8080` (or `pnpm run dev`)
   - Backend: `http://localhost:8000` (FastAPI with Uvicorn)
2. In the navigation sidebar, click on **Intelligence Command Center** (`/intelligence`).
3. The Command Center opens in high-clarity porcelain-white theme with the 8 integrated workspaces.

---

## 2. THE 8 WORKSPACES

### Workspace 1: Geographic Intelligence
- **Target Selection**: Pick candidate parcels from the PMRDA micro-market catalog (Hinjewadi, Wakad, Baner, Chakan, Kharadi, Hadapsar).
- **Coordinate Reference**: View precise WGS-84 geodetic coordinates and UTM Zone 43N projected metric coordinates (EPSG:32643).
- **Spatial Anchors**: Inspect proximity to PMC Development Plan buffers and major expressways.

### Workspace 2: Parcel & 12-Dimensional Features
- **Feature Vector Inspector**: Inspect the 12 model-ready numerical dimensions normalized for quantum circuits and machine learning.
- **Data Completeness**: View the completeness gauge and physical measurement units.

### Workspace 3: Suitability & 5D Risk Profiling
- **Suitability Grade**: Review the composite score $[0, 100]$ and letter grade (A+, A, B, C).
- **Factor Breakdown**: Analyze relative weights and individual scores for highways, metro, and civic utilities.
- **5-Dimensional Risk**: Review hazard alarms (river floodline intersections, hill slopes $> 15^\circ$, military defense clearance buffers) and statutory friction indices.

### Workspace 4: Financial Feasibility & Sensitivity Stress Tests
- **5 Financial Scenarios**: Compare Conservative, Balanced Baseline, Aggressive/Upside, Infrastructure-Led, and Budget-Constrained scenarios.
- **Project Economics**: Review acquisition cost, construction budget, total capex, GDV revenue, net margins, ROI %, and break-even years.
- **Sensitivity Matrix**: Inspect downside stress tests (-20% price, +20% cost) and upside potential.

### Workspace 5: Quantum ML Predictions
- **Model Selector**: Switch between VQC (Parameterized 4-Qubit Ansatz), QNN (Estimator), QSVM (Quantum Kernel), and Hybrid QML.
- **Classical Comparison**: Compare quantum predicted probability with classical Logistic Regression and Random Forest baselines.
- **Concurrence & Disclaimers**: View model agreement status and local CPU simulation disclosures.

### Workspace 6: Portfolio Optimization (HiGHS MILP & QAOA)
- **Budget Control**: Adjust the acquisition budget slider in ₹ Crore.
- **Classical Exact Solve**: Click **"Solve Classical (HiGHS)"** to obtain the branch-and-bound optimal parcel selection.
- **User-Triggered QAOA**: Select circuit depth ($p=1, 2, 3$) and click **"Trigger QAOA (Aer)"** to simulate the quantum approximate optimization algorithm.
- **Independent Validation**: Review raw capital expenditure, budget adherence, unpenalized ROI %, and approximation ratio.

### Workspace 7: Scenario Comparison & Pareto Frontiers
- **Multi-Parcel Tradeoffs**: Click **"Generate Frontier"** to evaluate all candidates across the risk-return spectrum.
- **Pareto Efficiency**: Identify non-dominated assets that optimize the risk-adjusted return frontier.

### Workspace 8: Decision Dossier & Human Review
- **Strategic Recommendation**: Review the institutional rating (`STRONG_ACQUISITION`, `QUALIFIED_ACQUISITION`, `FURTHER_DUE_DILIGENCE`, `DEFER_REJECT`).
- **Decision Drivers**: Review itemized positive and negative evidential factors.
- **Mandatory Due Diligence Checklist**: Review and interactively check off statutory verification items (7/12 extract, PMC DP 2041 zoning, site boundary survey, substation clearance).
- **Copy Markdown**: Click **"Copy Report Markdown"** to copy the publication-grade dossier to the clipboard for committee circulation.

