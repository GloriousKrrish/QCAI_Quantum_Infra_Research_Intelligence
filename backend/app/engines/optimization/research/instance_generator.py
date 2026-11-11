"""
instance_generator.py - Controlled Problem Instance Generator for Scientific Benchmarking.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Generates reproducible, scalable combinatorial optimization problem instances:
  - Real Estate Parcel Portfolio (Budget & Risk constraints)
  - 0/1 Knapsack (Capacity constraints)
  - P-Median Spatial Facility Location (Coverage & Cardinality)
  - Construction Resource Allocation (Bipartite matching)

Provides:
  - Mathematical QUBOModel
  - Independent unpenalized business objective evaluator
  - Independent constraint feasibility checker
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any, Callable, Union
import numpy as np

from ..qubo.qubo_model import QUBOModel
from ..problems.portfolio import RealEstatePortfolioBuilder, RealEstateAsset
from ..problems.knapsack import KnapsackProblemBuilder, KnapsackItem
from ..problems.facility_location import FacilityLocationBuilder, CandidateSite, DemandPoint
from ..problems.resource_allocation import ResourceAllocationBuilder, ConstructionSiteJob, EquipmentUnit
from .config import OptimizationProblemType


@dataclass
class ControlledInstance:
    """Encapsulates a generated problem instance with independent validators."""
    qubo: QUBOModel
    problem_type: OptimizationProblemType
    n_variables: int
    provenance: str
    metadata: Dict[str, Any]
    eval_unpenalized: Callable[[str], float]
    check_feasibility: Callable[[str], Tuple[bool, float, Dict[str, Any]]]


class ControlledProblemGenerator:
    """
    Factory for producing controlled, deterministic, scalable combinatorial problem instances.
    """

    @classmethod
    def generate_portfolio(
        cls,
        n_variables: int = 6,
        budget: Optional[float] = None,
        seed: int = 42,
        penalty_multiplier: Optional[float] = None,
    ) -> ControlledInstance:
        """
        Generates scalable Real Estate Portfolio selection instance.
        Minimizes -ROI + Risk + Diversification Penalty + P*(Budget Violation)^2.
        """
        rng = np.random.default_rng(seed)
        n = max(3, min(n_variables, 24))

        markets = ["Hinjewadi", "Wakad", "Baner", "Kharadi", "Chakan", "Hadapsar", "Wagholi", "Bavdhan"]
        assets: List[RealEstateAsset] = []

        total_cost = 0.0
        for i in range(n):
            cost = round(float(rng.uniform(4.0, 15.0)), 2)
            total_cost += cost
            roi = round(float(rng.uniform(8.0, 24.0)), 2)
            risk = round(float(rng.uniform(0.1, 0.7)), 2)
            mkt = markets[i % len(markets)]
            assets.append(
                RealEstateAsset(
                    id=f"ASSET_{i:02d}",
                    name=f"Parcel {i+1} ({mkt})",
                    expected_roi_pct=roi,
                    cost_cr=cost,
                    risk_score=risk,
                    micro_market=mkt,
                    provenance_tier="SYNTHETIC_CONTROLLED_PUNE",
                )
            )

        active_budget = budget if budget is not None else round(total_cost * 0.45, 1)

        builder = RealEstatePortfolioBuilder(
            assets=assets,
            total_budget_cr=active_budget,
            risk_aversion=0.5,
            diversification_penalty=1.5,
            budget_penalty_multiplier=penalty_multiplier,
        )
        qubo = builder.to_qubo(include_slack=False)

        costs = [a.cost_cr for a in assets]
        rois = [a.expected_roi_pct for a in assets]
        risks = [a.risk_score for a in assets]

        def eval_unpenalized(bitstring: str) -> float:
            clean_bstr = bitstring.replace(" ", "")
            # - sum ROI_i x_i + 0.5 * sum Risk_i * 10 * x_i
            unpenalized = 0.0
            for idx, ch in enumerate(clean_bstr[:n]):
                if ch == "1":
                    unpenalized += -rois[idx] + 0.5 * risks[idx] * 10.0
            return round(unpenalized, 4)

        def check_feasibility(bitstring: str) -> Tuple[bool, float, Dict[str, Any]]:
            clean_bstr = bitstring.replace(" ", "")
            spent = sum(costs[idx] for idx, ch in enumerate(clean_bstr[:n]) if ch == "1")
            violation = max(0.0, spent - active_budget)
            is_feas = violation <= 1e-4
            return is_feas, round(violation, 4), {
                "spent_cr": round(spent, 2),
                "budget_cr": active_budget,
                "selected_count": sum(1 for ch in clean_bstr[:n] if ch == "1"),
            }

        return ControlledInstance(
            qubo=qubo,
            problem_type=OptimizationProblemType.PORTFOLIO,
            n_variables=n,
            provenance="SYNTHETIC_CONTROLLED_PUNE",
            metadata={
                "problem_type": "portfolio",
                "budget_cr": active_budget,
                "asset_costs": costs,
                "asset_rois": rois,
                "penalty_multiplier": builder.penalty,
            },
            eval_unpenalized=eval_unpenalized,
            check_feasibility=check_feasibility,
        )

    @classmethod
    def generate_knapsack(
        cls,
        n_variables: int = 6,
        capacity: Optional[float] = None,
        seed: int = 42,
        penalty_multiplier: Optional[float] = None,
    ) -> ControlledInstance:
        """
        Generates scalable 0/1 Knapsack problem instance.
        """
        rng = np.random.default_rng(seed)
        n = max(3, min(n_variables, 20))

        items: List[KnapsackItem] = []
        total_weight = 0.0
        for i in range(n):
            w = round(float(rng.uniform(2.0, 10.0)), 1)
            v = round(float(rng.uniform(5.0, 25.0)), 1)
            total_weight += w
            items.append(
                KnapsackItem(
                    id=f"ITEM_{i:02d}",
                    name=f"Asset_Item_{i+1}",
                    value=v,
                    weight=w,
                )
            )

        active_cap = capacity if capacity is not None else round(total_weight * 0.5, 1)

        builder = KnapsackProblemBuilder(
            items=items,
            capacity=active_cap,
            penalty_multiplier=penalty_multiplier,
        )
        qubo = builder.to_qubo()

        weights = [it.weight for it in items]
        values = [it.value for it in items]

        def eval_unpenalized(bitstring: str) -> float:
            clean_bstr = bitstring.replace(" ", "")
            # Return negative total value for minimization objective
            val = sum(values[idx] for idx, ch in enumerate(clean_bstr[:n]) if ch == "1")
            return round(-val, 4)

        def check_feasibility(bitstring: str) -> Tuple[bool, float, Dict[str, Any]]:
            clean_bstr = bitstring.replace(" ", "")
            tot_w = sum(weights[idx] for idx, ch in enumerate(clean_bstr[:n]) if ch == "1")
            violation = max(0.0, tot_w - active_cap)
            is_feas = violation <= 1e-4
            return is_feas, round(violation, 4), {
                "total_weight": round(tot_w, 2),
                "capacity": active_cap,
                "selected_items": sum(1 for ch in clean_bstr[:n] if ch == "1"),
            }

        return ControlledInstance(
            qubo=qubo,
            problem_type=OptimizationProblemType.KNAPSACK,
            n_variables=qubo.num_variables,
            provenance="SYNTHETIC_BENCHMARK",
            metadata={
                "problem_type": "knapsack",
                "capacity": active_cap,
                "item_weights": weights,
                "item_values": values,
                "n_decision_items": n,
                "total_slack_variables": qubo.num_variables - n,
            },
            eval_unpenalized=eval_unpenalized,
            check_feasibility=check_feasibility,
        )

    @classmethod
    def generate_facility_location(
        cls,
        n_variables: int = 6,
        seed: int = 42,
        penalty_multiplier: Optional[float] = None,
    ) -> ControlledInstance:
        """
        Generates P-Median facility location instance.
        n_variables sites, selects k facilities.
        """
        rng = np.random.default_rng(seed)
        n = max(3, min(n_variables, 16))
        k = max(1, n // 3)

        sites: List[CandidateSite] = []
        for i in range(n):
            sites.append(
                CandidateSite(
                    id=f"SITE_{i:02d}",
                    name=f"Hub_{i+1}",
                    lat=18.52 + float(rng.uniform(-0.1, 0.1)),
                    lng=73.85 + float(rng.uniform(-0.1, 0.1)),
                    setup_cost=round(float(rng.uniform(10.0, 30.0)), 1),
                    capacity=100.0,
                )
            )

        demands: List[DemandPoint] = []
        for j in range(max(4, n)):
            demands.append(
                DemandPoint(
                    id=f"DEMAND_{j:02d}",
                    name=f"Zone_{j+1}",
                    lat=18.52 + float(rng.uniform(-0.1, 0.1)),
                    lng=73.85 + float(rng.uniform(-0.1, 0.1)),
                    demand_weight=round(float(rng.uniform(1.0, 5.0)), 1),
                )
            )

        card_pen = penalty_multiplier if penalty_multiplier is not None else 80.0
        builder = FacilityLocationBuilder(
            candidate_sites=sites,
            demand_points=demands,
            num_facilities_to_open=k,
            cardinality_penalty=card_pen,
        )
        qubo = builder.to_qubo()

        def eval_unpenalized(bitstring: str) -> float:
            clean_bstr = bitstring.replace(" ", "")
            # Sum setup costs of opened sites
            cost = sum(sites[idx].setup_cost for idx, ch in enumerate(clean_bstr[:n]) if ch == "1")
            return round(cost, 4)

        def check_feasibility(bitstring: str) -> Tuple[bool, float, Dict[str, Any]]:
            clean_bstr = bitstring.replace(" ", "")
            opened = sum(1 for ch in clean_bstr[:n] if ch == "1")
            violation = abs(opened - k)
            is_feas = (violation == 0)
            return is_feas, float(violation), {
                "opened_count": opened,
                "target_count": k,
            }

        return ControlledInstance(
            qubo=qubo,
            problem_type=OptimizationProblemType.FACILITY_LOCATION,
            n_variables=n,
            provenance="SYNTHETIC_SPATIAL_PUNE",
            metadata={
                "problem_type": "facility_location",
                "facilities_to_open": k,
                "num_candidate_sites": n,
            },
            eval_unpenalized=eval_unpenalized,
            check_feasibility=check_feasibility,
        )

    @classmethod
    def generate_resource_allocation(
        cls,
        n_variables: int = 6,
        seed: int = 42,
        penalty_multiplier: Optional[float] = None,
    ) -> ControlledInstance:
        """
        Generates Bipartite Matching resource scheduling problem.
        Variables = n_jobs * n_units. For n_variables total, creates grid sqrt(n).
        """
        n_jobs = max(2, int(np.floor(np.sqrt(n_variables))))
        n_units = max(2, n_variables // n_jobs)
        total_vars = n_jobs * n_units

        rng = np.random.default_rng(seed)

        jobs = [
            ConstructionSiteJob(
                id=f"JOB_{i}",
                site_name=f"Tower_{chr(65+i)}",
                required_equipment="Crane",
                priority_weight=round(float(rng.uniform(1.0, 5.0)), 1),
                duration_days=int(rng.integers(5, 20)),
                cost_per_day=round(float(rng.uniform(2.0, 8.0)), 1),
            )
            for i in range(n_jobs)
        ]

        units = [
            EquipmentUnit(
                id=f"CRANE_{u}",
                equipment_type="Crane",
                efficiency_multiplier=round(float(rng.uniform(0.8, 1.2)), 2),
                daily_lease_cost=round(float(rng.uniform(1.5, 4.0)), 1),
            )
            for u in range(n_units)
        ]

        pen = penalty_multiplier if penalty_multiplier is not None else 100.0
        builder = ResourceAllocationBuilder(jobs=jobs, equipment_units=units, one_to_one_penalty=pen)
        qubo = builder.to_qubo()

        def eval_unpenalized(bitstring: str) -> float:
            clean_bstr = bitstring.replace(" ", "")
            # Simple priority cost weighting
            cost = 0.0
            for j_idx in range(n_jobs):
                for u_idx in range(n_units):
                    v_idx = j_idx * n_units + u_idx
                    if v_idx < len(clean_bstr) and clean_bstr[v_idx] == "1":
                        cost += jobs[j_idx].priority_weight * units[u_idx].daily_lease_cost
            return round(cost, 4)

        def check_feasibility(bitstring: str) -> Tuple[bool, float, Dict[str, Any]]:
            clean_bstr = bitstring.replace(" ", "")
            # Check each job has <= 1 unit, each unit <= 1 job
            violations = 0
            # Job checks
            for j_idx in range(n_jobs):
                j_count = sum(1 for u_idx in range(n_units) if clean_bstr[j_idx * n_units + u_idx] == "1")
                if j_count > 1:
                    violations += (j_count - 1)
            # Unit checks
            for u_idx in range(n_units):
                u_count = sum(1 for j_idx in range(n_jobs) if clean_bstr[j_idx * n_units + u_idx] == "1")
                if u_count > 1:
                    violations += (u_count - 1)

            is_feas = (violations == 0)
            return is_feas, float(violations), {"violations": violations}

        return ControlledInstance(
            qubo=qubo,
            problem_type=OptimizationProblemType.RESOURCE_ALLOCATION,
            n_variables=total_vars,
            provenance="SYNTHETIC_EQUIPMENT_ALLOCATION",
            metadata={
                "problem_type": "resource_allocation",
                "n_jobs": n_jobs,
                "n_units": n_units,
                "total_vars": total_vars,
            },
            eval_unpenalized=eval_unpenalized,
            check_feasibility=check_feasibility,
        )

    @classmethod
    def generate(
        cls,
        problem_type: Union[str, OptimizationProblemType] = "portfolio",
        n_variables: int = 6,
        seed: int = 42,
        penalty_multiplier: Optional[float] = None,
        **kwargs,
    ) -> ControlledInstance:
        """Central factory method."""
        p_type = problem_type.value if isinstance(problem_type, OptimizationProblemType) else str(problem_type).lower()

        if "portfolio" in p_type:
            return cls.generate_portfolio(n_variables=n_variables, seed=seed, penalty_multiplier=penalty_multiplier)
        elif "knapsack" in p_type:
            return cls.generate_knapsack(n_variables=n_variables, seed=seed, penalty_multiplier=penalty_multiplier)
        elif "facility" in p_type:
            return cls.generate_facility_location(n_variables=n_variables, seed=seed, penalty_multiplier=penalty_multiplier)
        elif "resource" in p_type:
            return cls.generate_resource_allocation(n_variables=n_variables, seed=seed, penalty_multiplier=penalty_multiplier)
        else:
            return cls.generate_portfolio(n_variables=n_variables, seed=seed, penalty_multiplier=penalty_multiplier)

