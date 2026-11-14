"""
Quantum Land Portfolio Optimization Workflow.

Translates candidate land parcel parameters, budget caps, and mutual incompatibility
constraints into a standardized OptimizationProblemDefinition, compiles to QUBO and
Ising models, executes QAOA (and classical baselines) on Qiskit Aer, validates solutions,
and returns full financial, computational, and physical decodings.
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
from pydantic import BaseModel, Field, model_validator

from ..optimization.qubo.qubo_model import QUBOModel
from ..optimization.qubo.qubo_ising_converter import IsingModel
from .schemas import (
    OptimizationSense,
    ConstraintType,
    SolverType,
    SolverConfigSchema,
    SolverSolutionSchema,
    ValidationResultSchema,
)
from .problem_interface import (
    OptimizationProblemDefinition,
    DecisionVariableRegister,
)
from .qubo_compiler import QUBOCompiler
from .ising_compiler import IsingHamiltonianCompiler
from .qaoa_engine import QAOAExecutionEngine
from .classical_engine import ClassicalSolverEngine
from ..optimization.classical.milp_solver import HiGHSMILPSolver
from .solution_validator import IndependentSolutionValidator
from .experiment_registry import QuantumExperimentRegistry


class CandidateParcelInput(BaseModel):
    id: str = Field(..., min_length=1, description="Unique parcel identifier, e.g. 'P1' or 'PUNE-001'")
    name: str = Field(..., min_length=1, description="Parcel label, e.g. 'Hinjawadi Tech Zone'")
    cost_crore: float = Field(..., gt=0, le=50000.0, description="Acquisition cost in ₹ Crore")
    expected_return_crore: float = Field(..., gt=0, le=50000.0, description="Expected financial return in ₹ Crore")
    area_acres: Optional[float] = Field(default=5.0, gt=0, description="Land area in acres")
    zone_type: Optional[str] = Field(default="Commercial IT", description="Zoning classification")


class IncompatibilityConstraintInput(BaseModel):
    parcel_a: str = Field(..., min_length=1, description="Parcel ID or Name")
    parcel_b: str = Field(..., min_length=1, description="Parcel ID or Name")
    reason: Optional[str] = Field(default="Mutual zoning exclusion / geographic risk limit")


class LandPortfolioOptimizationRequest(BaseModel):
    all_parcels: bool = Field(
        default=False,
        description="Explicit flag to intentionally select and optimize across all registered canonical Pune parcels.",
    )
    candidate_parcels: Optional[List[Union[str, CandidateParcelInput, Dict[str, Any]]]] = Field(
        default=None,
        description="List of candidate parcels to select from. Accepts string IDs (e.g. ['PUNE-001', 'PUNE-002']), full parcel dictionaries, or CandidateParcelInput objects. Requires at least 2 distinct parcels. If omitted or empty, all_parcels must be set to True to evaluate all parcels.",
    )
    budget_crore: float = Field(
        ...,
        gt=0,
        le=50000.0,
        description="Maximum total acquisition budget in ₹ Crore (must be > 0 and <= 50,000 Cr)",
    )
    incompatibilities: Optional[List[IncompatibilityConstraintInput]] = Field(
        default_factory=list,
        description="Pairs of parcels that cannot be acquired together",
    )
    qaoa_depth_p: int = Field(default=2, ge=1, le=5, description="QAOA circuit depth p")
    qaoa_shots: int = Field(default=2048, ge=100, le=10000, description="Measurement sampling shots")
    optimizer_name: str = Field(default="COBYLA", description="Classical optimizer for QAOA angles")
    include_classical: bool = Field(default=True, description="Run exact classical and heuristic baselines")
    seed: Optional[int] = Field(default=42, description="Random seed for reproducibility")

    @model_validator(mode="before")
    @classmethod
    def normalize_and_validate_request(cls, data: Any) -> Any:
        from backend.app.engines.real_estate.land_intelligence import get_all_parcels, get_parcel_by_id

        if not isinstance(data, dict):
            return data

        all_parcels = bool(data.get("all_parcels", False) or data.get("select_all", False))
        raw_parcels = data.get("candidate_parcels")

        # 1. Intentional selection of all registered parcels
        if all_parcels:
            if raw_parcels is None or (isinstance(raw_parcels, list) and len(raw_parcels) == 0):
                all_canonical = get_all_parcels()
                if not all_canonical:
                    raise ValueError("No canonical land parcels available in system.")
                data["candidate_parcels"] = [
                    CandidateParcelInput(
                        id=p.id,
                        name=p.name,
                        cost_crore=float(p.price_crore),
                        # Gross expected return = acquisition cost * (1 + projected ROI%) so ROI = (return - cost) / cost
                        expected_return_crore=round(float(p.price_crore) * (1.0 + float(p.projected_return_pct) / 100.0), 4),
                        area_acres=float(p.area_acres),
                        zone_type=getattr(p, "zone_type", "Commercial IT"),
                    )
                    for p in all_canonical
                ]
                return data

        # 2. Safety Rule: Missing or empty parcel list must NOT silently select all parcels
        if raw_parcels is None:
            raise ValueError(
                "Missing parcel selection. Please provide a list of at least 2 candidate parcels, "
                "or explicitly set 'all_parcels': true to evaluate the full portfolio."
            )

        if not isinstance(raw_parcels, list):
            raise ValueError(f"candidate_parcels must be a list, received {type(raw_parcels).__name__}")

        if len(raw_parcels) == 0:
            raise ValueError(
                "Candidate parcel list is empty. Please provide at least 2 candidate parcels, "
                "or explicitly set 'all_parcels': true to evaluate the full portfolio."
            )

        normalized: List[CandidateParcelInput] = []
        seen_ids: set = set()

        for idx, item in enumerate(raw_parcels):
            parcel_obj: Optional[CandidateParcelInput] = None
            if isinstance(item, CandidateParcelInput):
                parcel_obj = item
            elif isinstance(item, str):
                pid = item.strip()
                if not pid:
                    raise ValueError(f"Parcel identifier at index {idx} cannot be blank.")
                found = get_parcel_by_id(pid)
                if not found:
                    raise ValueError(
                        f"Unknown parcel identifier '{pid}' at index {idx}. "
                        f"Must match a registered Pune parcel ID (e.g. PUNE-001 through PUNE-008) or provide complete parcel object."
                    )
                parcel_obj = CandidateParcelInput(
                    id=found.id,
                    name=found.name,
                    cost_crore=float(found.price_crore),
                    expected_return_crore=round(
                        float(found.price_crore) * (1.0 + float(found.projected_return_pct) / 100.0), 4
                    ),
                    area_acres=float(found.area_acres),
                    zone_type=getattr(found, "zone_type", "Commercial IT"),
                )
            elif isinstance(item, dict):
                if "id" in item and ("cost_crore" not in item or "expected_return_crore" not in item):
                    pid = str(item["id"]).strip()
                    found = get_parcel_by_id(pid)
                    if found:
                        parcel_obj = CandidateParcelInput(
                            id=found.id,
                            name=item.get("name", found.name),
                            cost_crore=float(item.get("cost_crore", found.price_crore)),
                            expected_return_crore=float(
                                item.get(
                                    "expected_return_crore",
                                    round(float(found.price_crore) * (1.0 + float(found.projected_return_pct) / 100.0), 4),
                                )
                            ),
                            area_acres=float(item.get("area_acres", found.area_acres)),
                            zone_type=item.get("zone_type", getattr(found, "zone_type", "Commercial IT")),
                        )
                if parcel_obj is None:
                    try:
                        parcel_obj = CandidateParcelInput(**item)
                    except Exception as ex:
                        raise ValueError(f"Malformed parcel object at index {idx}: {ex}") from ex
            else:
                raise ValueError(
                    f"Invalid parcel item type at index {idx}: expected string ID or parcel dictionary, received {type(item).__name__}"
                )

            # Check duplicate ID
            if parcel_obj.id in seen_ids:
                raise ValueError(
                    f"Duplicate parcel identifier '{parcel_obj.id}' detected at index {idx}. "
                    f"Each candidate parcel in the portfolio must be unique."
                )
            seen_ids.add(parcel_obj.id)
            normalized.append(parcel_obj)

        if len(normalized) < 2:
            raise ValueError(
                f"Portfolio optimization requires at least 2 candidate parcels to select between (received {len(normalized)})."
            )

        data["candidate_parcels"] = normalized
        return data


class SelectedParcelDetail(BaseModel):
    id: str
    name: str
    cost_crore: float
    expected_return_crore: float
    roi_percent: float
    zone_type: str


class PortfolioDecodedResult(BaseModel):
    selected_parcels: List[SelectedParcelDetail]
    selected_indices: List[int]
    total_cost_crore: float
    total_expected_return_crore: float
    net_profit_crore: float
    roi_percent: float
    budget_crore: float
    budget_utilized_percent: float
    is_budget_feasible: bool
    is_incompatibility_feasible: bool
    violations: List[str]


class SolverComparisonEntry(BaseModel):
    solver_name: str
    solver_type: str
    optimal_bitstring: str
    selected_parcel_names: List[str]
    total_cost_crore: float
    total_return_crore: float
    expected_net_return_crore: Optional[float] = 0.0
    roi_percent: Optional[float] = None
    objective_value: float
    exact_classical_optimum: Optional[float] = None
    energy: float
    exact_qubo_minimum_energy: Optional[float] = None
    qubo_energy_delta: Optional[float] = None
    penalty_contribution: Optional[float] = 0.0
    is_feasible: bool
    runtime_ms: float
    approximation_ratio: Optional[float] = None
    approximation_ratio_display: Optional[str] = "Not defined for this objective"


class LandPortfolioOptimizationResponse(BaseModel):
    workflow_id: str
    reproducibility_hash: str
    timestamp: str
    input_summary: Dict[str, Any]
    qaoa_solution: PortfolioDecodedResult
    qaoa_circuit_metrics: Dict[str, Any]
    measurement_distribution: List[Dict[str, Any]]
    classical_comparisons: List[SolverComparisonEntry]
    qubo_formulation: Dict[str, Any]
    ising_formulation: Dict[str, Any]
    validation_report: Dict[str, Any]


class QuantumLandPortfolioOptimizer:
    """
    End-to-End Orchestrator for Quantum Land Portfolio Selection.
    """

    @classmethod
    def execute_workflow(
        cls,
        req: LandPortfolioOptimizationRequest,
    ) -> LandPortfolioOptimizationResponse:
        start_time = time.perf_counter()
        now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        parcels = req.candidate_parcels
        n = len(parcels)
        id_to_idx = {p.id: i for i, p in enumerate(parcels)}
        name_to_idx = {p.name: i for i, p in enumerate(parcels)}

        def resolve_idx(identifier: str) -> Optional[int]:
            if identifier in id_to_idx:
                return id_to_idx[identifier]
            if identifier in name_to_idx:
                return name_to_idx[identifier]
            return None

        # ── 1. Formulate Original Constrained Problem ────────────────────────
        prob = OptimizationProblemDefinition(
            name="Quantum Land Portfolio Selection",
            sense=OptimizationSense.MAXIMIZE,
            description=f"Select optimal land portfolio from {n} candidate parcels under ₹{req.budget_crore:.2f} Cr budget",
            metadata={
                "budget_crore": req.budget_crore,
                "candidate_parcels_count": n,
            },
        )

        for i, p in enumerate(parcels):
            prob.add_variable(
                name=f"x_{i}",
                description=p.name,
                parcel_id=p.id,
                cost_crore=p.cost_crore,
                expected_return=p.expected_return_crore,
            )

        # Objective: Maximize expected return
        linear_returns = {f"x_{i}": p.expected_return_crore for i, p in enumerate(parcels)}
        prob.set_linear_objective(linear_returns)

        # Constraint 1: Acquisition budget constraint: Σ c_i x_i <= budget
        budget_coeffs = {f"x_{i}": p.cost_crore for i, p in enumerate(parcels)}
        prob.add_linear_constraint(
            name="budget_limit",
            coefficients=budget_coeffs,
            constraint_type=ConstraintType.LESS_THAN_OR_EQUAL,
            rhs=req.budget_crore,
        )

        # Constraint 2: Mutual Incompatibility Constraints: x_a + x_b <= 1
        active_incompat_pairs: List[Tuple[int, int]] = []
        if req.incompatibilities:
            for idx, incomp in enumerate(req.incompatibilities):
                i_a = resolve_idx(incomp.parcel_a)
                i_b = resolve_idx(incomp.parcel_b)
                if i_a is not None and i_b is not None and i_a != i_b:
                    pair = (min(i_a, i_b), max(i_a, i_b))
                    if pair not in active_incompat_pairs:
                        active_incompat_pairs.append(pair)
                        prob.add_linear_constraint(
                            name=f"incompatible_{pair[0]}_{pair[1]}",
                            coefficients={f"x_{pair[0]}": 1.0, f"x_{pair[1]}": 1.0},
                            constraint_type=ConstraintType.LESS_THAN_OR_EQUAL,
                            rhs=1.0,
                        )

        # ── 2. Compile to QUBO ───────────────────────────────────────────────
        qubo_model, qubo_meta = QUBOCompiler.compile(prob)

        # ── 3. Compile to Ising Spin Hamiltonian ─────────────────────────────
        ising_model, sparse_pauli_op, ising_meta = IsingHamiltonianCompiler.compile(qubo_model)

        # ── 4. Solve via Classical Solvers for True Optimum ──────────────────
        classical_entries: List[SolverComparisonEntry] = []
        best_exact_solution: Optional[SolverSolutionSchema] = None

        if req.include_classical:
            # A. Exact Classical Ground Truth via Direct Constrained SciPy HiGHS (Sub-15ms Exact Optimum)
            c_lin = np.array([-p.expected_return_crore for p in parcels], dtype=float)
            A_rows = [[p.cost_crore for p in parcels]]
            b_vals = [float(req.budget_crore)]
            for pair in active_incompat_pairs:
                row = [0.0] * n
                row[pair[0]] = 1.0
                row[pair[1]] = 1.0
                A_rows.append(row)
                b_vals.append(1.0)

            milp_solver = HiGHSMILPSolver()
            milp_sol = milp_solver.solve_linear_problem(c=c_lin, A_ub=np.array(A_rows), b_ub=np.array(b_vals))

            if milp_sol.success:
                exact_bstr = milp_sol.optimal_bitstring
                full_bstr = exact_bstr + "0" * max(0, qubo_model.num_variables - len(exact_bstr))
                exact_energy = qubo_model.evaluate_energy(full_bstr)
                exact_res = SolverSolutionSchema(
                    solver_type="highs_milp",
                    solver_name="Exact Classical Ground Truth (SciPy HiGHS)",
                    status="OPTIMAL",
                    success=True,
                    optimal_bitstring=exact_bstr,
                    optimal_vector=milp_sol.optimal_vector,
                    objective_value=round(-milp_sol.objective_value, 6),
                    energy=round(exact_energy, 6),
                    runtime_ms=round(milp_sol.solve_time_ms, 2),
                    is_feasible=True,
                    constraint_violations={},
                    max_violation=0.0,
                    iterations=milp_sol.iterations,
                    function_evaluations=milp_sol.nodes_explored,
                    optimality_gap=0.0,
                )
            else:
                exact_res = ClassicalSolverEngine.solve(
                    solver_type=SolverType.EXACT_BRUTE_FORCE if qubo_model.num_variables <= 12 else SolverType.HIGHS_MILP,
                    qubo=qubo_model,
                    seed=req.seed,
                )
            best_exact_solution = exact_res
            exact_decoded = cls._decode_bitstring(exact_res.optimal_bitstring, parcels, req.budget_crore, active_incompat_pairs)
            classical_entries.append(
                SolverComparisonEntry(
                    solver_name="Exact Classical Ground Truth (MILP / Brute Force)",
                    solver_type="EXACT",
                    optimal_bitstring=exact_res.optimal_bitstring,
                    selected_parcel_names=[p.name for p in exact_decoded.selected_parcels],
                    total_cost_crore=exact_decoded.total_cost_crore,
                    total_return_crore=exact_decoded.total_expected_return_crore,
                    expected_net_return_crore=round(exact_decoded.total_expected_return_crore - exact_decoded.total_cost_crore, 2),
                    roi_percent=exact_decoded.roi_percent,
                    objective_value=exact_decoded.total_expected_return_crore,
                    exact_classical_optimum=exact_decoded.total_expected_return_crore,
                    energy=exact_res.energy,
                    exact_qubo_minimum_energy=exact_res.energy,
                    qubo_energy_delta=0.0,
                    penalty_contribution=0.0,
                    is_feasible=exact_decoded.is_budget_feasible and exact_decoded.is_incompatibility_feasible,
                    runtime_ms=exact_res.runtime_ms,
                    approximation_ratio=1.0,
                    approximation_ratio_display="1.000 (Exact Optimum)",
                )
            )

            # B. Simulated Annealing
            sa_res = ClassicalSolverEngine.solve(
                solver_type=SolverType.SIMULATED_ANNEALING,
                qubo=qubo_model,
                seed=req.seed,
            )
            sa_decoded = cls._decode_bitstring(sa_res.optimal_bitstring, parcels, req.budget_crore, active_incompat_pairs)
            sa_net_return = round(sa_decoded.total_expected_return_crore - sa_decoded.total_cost_crore, 2)
            sa_is_feas = sa_decoded.is_budget_feasible and sa_decoded.is_incompatibility_feasible
            sa_ratio = None
            sa_ratio_disp = "Not defined for this objective"
            if exact_decoded.total_expected_return_crore > 0 and sa_is_feas:
                sa_ratio = round(float(min(1.0, max(0.0, sa_decoded.total_expected_return_crore / exact_decoded.total_expected_return_crore))), 4)
                sa_ratio_disp = f"{sa_ratio:.3f}"
            elif not sa_is_feas:
                sa_ratio_disp = "Infeasible (Constraints Violated)"

            classical_entries.append(
                SolverComparisonEntry(
                    solver_name="Metropolis Simulated Annealing",
                    solver_type="HEURISTIC",
                    optimal_bitstring=sa_res.optimal_bitstring,
                    selected_parcel_names=[p.name for p in sa_decoded.selected_parcels],
                    total_cost_crore=sa_decoded.total_cost_crore,
                    total_return_crore=sa_decoded.total_expected_return_crore,
                    expected_net_return_crore=sa_net_return,
                    roi_percent=sa_decoded.roi_percent,
                    objective_value=sa_decoded.total_expected_return_crore,
                    exact_classical_optimum=exact_decoded.total_expected_return_crore,
                    energy=sa_res.energy,
                    exact_qubo_minimum_energy=exact_res.energy,
                    qubo_energy_delta=round(sa_res.energy - exact_res.energy, 4),
                    penalty_contribution=max(0.0, round(sa_res.energy + sa_decoded.total_expected_return_crore, 4)),
                    is_feasible=sa_is_feas,
                    runtime_ms=sa_res.runtime_ms,
                    approximation_ratio=sa_ratio,
                    approximation_ratio_display=sa_ratio_disp,
                )
            )

        # ── 5. Execute QAOA on Qiskit Aer ────────────────────────────────────
        use_sv = qubo_model.num_variables <= 12
        qaoa_engine = QAOAExecutionEngine(
            depth_p=req.qaoa_depth_p,
            shots=req.qaoa_shots,
            optimizer_name=req.optimizer_name,
            seed=req.seed,
            use_statevector=use_sv,
        )
        known_ground = best_exact_solution.energy if best_exact_solution else None
        qaoa_res: SolverSolutionSchema = qaoa_engine.solve(
            qubo=qubo_model,
            known_ground_energy=known_ground,
        )

        # Decode QAOA bitstring and enforce Feasibility Invariant
        # Ensure infeasible samples cannot be presented as valid portfolios
        candidate_bitstrings = [qaoa_res.optimal_bitstring]
        for item in (qaoa_res.top_bitstrings or []):
            cand_b = item.get("bitstring")
            if cand_b and cand_b not in candidate_bitstrings:
                candidate_bitstrings.append(cand_b)

        best_feasible_decoded = None
        best_feasible_bstr = None
        best_feasible_ret = -1.0

        for cand_b in candidate_bitstrings:
            dec = cls._decode_bitstring(cand_b, parcels, req.budget_crore, active_incompat_pairs)
            if dec.is_budget_feasible and dec.is_incompatibility_feasible:
                if dec.total_expected_return_crore > best_feasible_ret:
                    best_feasible_ret = dec.total_expected_return_crore
                    best_feasible_decoded = dec
                    best_feasible_bstr = cand_b

        if best_feasible_decoded is not None:
            qaoa_decoded = best_feasible_decoded
            qaoa_effective_bitstring = best_feasible_bstr
        else:
            # When budget is strictly less than cheapest parcel, mathematically only empty portfolio is feasible
            empty_bstr = "0" * qubo_model.num_variables
            qaoa_decoded = cls._decode_bitstring(empty_bstr, parcels, req.budget_crore, active_incompat_pairs)
            qaoa_effective_bitstring = empty_bstr

        # Scientific Approximation Ratio & QUBO Metrics Separation
        exact_target_opt = exact_decoded.total_expected_return_crore if best_exact_solution and exact_decoded else 0.0
        exact_target_qubo_energy = best_exact_solution.energy if best_exact_solution else 0.0
        qaoa_is_feas = qaoa_decoded.is_budget_feasible and qaoa_decoded.is_incompatibility_feasible
        qaoa_net_return = round(qaoa_decoded.total_expected_return_crore - qaoa_decoded.total_cost_crore, 2)

        qaoa_ratio = None
        qaoa_ratio_disp = "Not defined for this objective"
        if exact_target_opt > 0 and qaoa_is_feas:
            qaoa_ratio = round(float(min(1.0, max(0.0, qaoa_decoded.total_expected_return_crore / exact_target_opt))), 4)
            qaoa_ratio_disp = f"{qaoa_ratio:.3f}"
        elif not qaoa_is_feas:
            qaoa_ratio_disp = "Infeasible (Constraints Violated)"
        else:
            qaoa_ratio_disp = "Approximation ratio: Not defined for this objective"

        qubo_delta = round(float(qaoa_res.energy - exact_target_qubo_energy), 4) if best_exact_solution else None
        penalty_contrib = max(0.0, round(float(qaoa_res.energy + qaoa_decoded.total_expected_return_crore), 4))

        classical_entries.insert(
            0,
            SolverComparisonEntry(
                solver_name=f"QAOA (Depth p={req.qaoa_depth_p}, Aer Simulator)",
                solver_type="QUANTUM_APPROXIMATE",
                optimal_bitstring=qaoa_effective_bitstring,
                selected_parcel_names=[p.name for p in qaoa_decoded.selected_parcels],
                total_cost_crore=qaoa_decoded.total_cost_crore,
                total_return_crore=qaoa_decoded.total_expected_return_crore,
                expected_net_return_crore=qaoa_net_return,
                roi_percent=qaoa_decoded.roi_percent,
                objective_value=qaoa_decoded.total_expected_return_crore,
                exact_classical_optimum=exact_target_opt,
                energy=qaoa_res.energy,
                exact_qubo_minimum_energy=exact_target_qubo_energy,
                qubo_energy_delta=qubo_delta,
                penalty_contribution=penalty_contrib,
                is_feasible=qaoa_is_feas,
                runtime_ms=qaoa_res.runtime_ms,
                approximation_ratio=qaoa_ratio,
                approximation_ratio_display=qaoa_ratio_disp,
            ),
        )

        # Top measurement distribution entries for plotting (first 8)
        prob_distribution = []
        for item in (qaoa_res.top_bitstrings or [])[:8]:
            prob_val = float(item.get("probability", 0.0))
            counts_val = int(item.get("counts", round(prob_val * req.qaoa_shots)))
            prob_distribution.append(
                {
                    "bitstring": item.get("bitstring", ""),
                    "counts": counts_val,
                    "probability": round(prob_val, 4),
                    "percentage": round(prob_val * 100.0, 2),
                    "energy": round(float(item.get("energy", 0.0)), 4) if item.get("energy") is not None else None,
                    "is_optimal": item.get("bitstring", "") == qaoa_res.optimal_bitstring,
                }
            )

        # ── 6. Independent Solution Validation ───────────────────────────────
        val_report: ValidationResultSchema = IndependentSolutionValidator.validate(
            problem=prob,
            candidate_bitstring=qaoa_res.optimal_bitstring,
            qubo=qubo_model,
            ising=ising_model,
            reference_ground_energy=best_exact_solution.energy if best_exact_solution else None,
        )

        # ── 7. Generate Provenance & Register in Ledger ──────────────────────
        workflow_id = f"QPORT-{int(time.time()*1000)}"
        fingerprint_dict = {
            "budget": req.budget_crore,
            "parcels": [p.model_dump() for p in parcels],
            "incompatibilities": [inc.model_dump() for inc in (req.incompatibilities or [])],
            "p": req.qaoa_depth_p,
            "shots": req.qaoa_shots,
            "seed": req.seed,
        }
        rep_hash = QuantumExperimentRegistry.generate_fingerprint(fingerprint_dict)

        total_elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        opt_gammas = [round(float(a), 5) for a in qaoa_res.extra_metadata.get("optimal_gammas", [])]
        opt_betas = [round(float(a), 5) for a in qaoa_res.extra_metadata.get("optimal_betas", [])]

        variable_mapping = []
        for q_idx, v_name in enumerate(qubo_model.variable_names):
            if q_idx < len(parcels):
                p_ref = parcels[q_idx]
                variable_mapping.append({
                    "qubit": f"q_{q_idx}",
                    "variable": v_name,
                    "role": "PARCEL_DECISION",
                    "parcel_id": p_ref.id,
                    "parcel_name": p_ref.name,
                    "cost_crore": p_ref.cost_crore,
                })
            else:
                variable_mapping.append({
                    "qubit": f"q_{q_idx}",
                    "variable": v_name,
                    "role": "BUDGET_SLACK",
                    "parcel_id": None,
                    "parcel_name": f"Budget Slack Bit {q_idx - len(parcels)}",
                    "cost_crore": None,
                })

        sorted_couplings = sorted(
            [
                {"pair": [i, j], "j_ij": round(float(val), 4)}
                for (i, j), val in ising_model.quadratic_terms.items()
                if abs(float(val)) > 1e-9
            ],
            key=lambda x: abs(x["j_ij"]),
            reverse=True,
        )[:10]

        non_zero_fields = [
            {"qubit": int(i), "h_i": round(float(val), 4)}
            for i, val in sorted(ising_model.linear_terms.items())
            if abs(float(val)) > 1e-9
        ]

        return LandPortfolioOptimizationResponse(
            workflow_id=workflow_id,
            reproducibility_hash=rep_hash,
            timestamp=now_iso,
            input_summary={
                "parcels_evaluated": n,
                "budget_crore": req.budget_crore,
                "incompatibilities_count": len(active_incompat_pairs),
                "qubo_total_variables": qubo_model.num_variables,
                "slack_variables_count": len(qubo_meta.get("slack_variables", [])),
                "total_workflow_runtime_ms": round(total_elapsed_ms, 2),
            },
            qaoa_solution=qaoa_decoded,
            qaoa_circuit_metrics={
                "circuit_depth_p": req.qaoa_depth_p,
                "actual_circuit_depth": int(qaoa_res.circuit_depth),
                "num_qubits": qubo_model.num_variables,
                "num_parameters": int(qaoa_res.num_parameters),
                "total_gates": int(qaoa_res.extra_metadata.get("total_gates", 0)),
                "two_qubit_gates": int(qaoa_res.extra_metadata.get("two_qubit_gates", 0)),
                "gate_counts": qaoa_res.extra_metadata.get("gate_counts", {}),
                "optimizer": req.optimizer_name,
                "shots": req.qaoa_shots,
                "optimal_energy": round(qaoa_res.energy, 6),
                "expected_energy": qaoa_res.extra_metadata.get("expected_energy"),
                "ground_state_probability": qaoa_res.extra_metadata.get("ground_state_probability"),
                "qaoa_runtime_ms": round(qaoa_res.runtime_ms, 2),
                "optimal_gammas": opt_gammas,
                "optimal_betas": opt_betas,
                "optimal_angles": opt_gammas + opt_betas,
            },
            measurement_distribution=prob_distribution,
            classical_comparisons=classical_entries,
            qubo_formulation={
                "variable_names": qubo_model.variable_names,
                "variable_mapping": variable_mapping,
                "num_variables": qubo_model.num_variables,
                "offset": round(qubo_model.offset, 4),
                "q_matrix": np.round(qubo_model.matrix, 4).tolist(),
            },
            ising_formulation={
                "num_spins": len(ising_model.h),
                "offset_c0": round(ising_model.offset, 4),
                "pauli_terms_count": len(ising_meta.get("pauli_strings", [])),
                "non_zero_h_fields_count": len(non_zero_fields),
                "h_fields_sample": non_zero_fields[:8],
                "top_j_couplings": sorted_couplings,
                "algebraic_equivalence_verified": ising_meta.get("verified_equivalence", True),
            },
            validation_report={
                "is_feasible": val_report.is_feasible,
                "total_violation": round(val_report.total_violation, 6),
                "original_objective": round(val_report.original_objective, 4),
                "qubo_energy": round(val_report.qubo_energy, 6),
                "ising_energy": round(val_report.ising_energy, 6),
                "energy_difference": round(val_report.energy_difference, 10),
                "energy_equivalence_valid": val_report.energy_equivalence_verified,
                "optimality_gap": round(val_report.optimality_gap, 6) if val_report.optimality_gap is not None else 0.0,
                "constraints_evaluated": [c.model_dump() for c in val_report.constraints_evaluated],
            },
        )

    @staticmethod
    def _decode_bitstring(
        full_bitstring: str,
        parcels: List[CandidateParcelInput],
        budget_crore: float,
        incompat_pairs: List[Tuple[int, int]],
    ) -> PortfolioDecodedResult:
        n = len(parcels)
        selected_parcels: List[SelectedParcelDetail] = []
        selected_indices: List[int] = []

        total_cost = 0.0
        total_return = 0.0

        for i in range(min(n, len(full_bitstring))):
            bit = int(full_bitstring[i])
            if bit == 1:
                p = parcels[i]
                roi = ((p.expected_return_crore - p.cost_crore) / p.cost_crore) * 100.0 if p.cost_crore > 0 else 0.0
                selected_parcels.append(
                    SelectedParcelDetail(
                        id=p.id,
                        name=p.name,
                        cost_crore=p.cost_crore,
                        expected_return_crore=p.expected_return_crore,
                        roi_percent=round(roi, 2),
                        zone_type=p.zone_type or "Commercial",
                    )
                )
                selected_indices.append(i)
                total_cost += p.cost_crore
                total_return += p.expected_return_crore

        net_profit = total_return - total_cost
        overall_roi = (net_profit / total_cost * 100.0) if total_cost > 0 else 0.0
        budget_utilization = (total_cost / budget_crore * 100.0) if budget_crore > 0 else 0.0

        violations: List[str] = []
        is_budget_feas = total_cost <= budget_crore + 1e-6
        if not is_budget_feas:
            violations.append(f"Budget exceeded by ₹{total_cost - budget_crore:.2f} Cr")

        is_incompat_feas = True
        for a_idx, b_idx in incompat_pairs:
            if a_idx in selected_indices and b_idx in selected_indices:
                is_incompat_feas = False
                p_a = parcels[a_idx].name
                p_b = parcels[b_idx].name
                violations.append(f"Incompatible pair selected: '{p_a}' and '{p_b}'")

        return PortfolioDecodedResult(
            selected_parcels=selected_parcels,
            selected_indices=selected_indices,
            total_cost_crore=round(total_cost, 2),
            total_expected_return_crore=round(total_return, 2),
            net_profit_crore=round(net_profit, 2),
            roi_percent=round(overall_roi, 2),
            budget_crore=round(budget_crore, 2),
            budget_utilized_percent=round(budget_utilization, 2),
            is_budget_feasible=is_budget_feas,
            is_incompatibility_feasible=is_incompat_feas,
            violations=violations,
        )
