import sys, os
sys.path.insert(0, os.path.abspath("."))
import numpy as np

from backend.app.engines.real_estate.land_intelligence import get_all_parcels
from backend.app.engines.quantum_core.portfolio_workflow import (
    QuantumLandPortfolioOptimizer,
    LandPortfolioOptimizationRequest,
    CandidateParcelInput,
)
from backend.app.engines.optimization.classical.milp_solver import HiGHSMILPSolver

def audit_boundary():
    parcels = get_all_parcels()
    candidate_inputs = [
        CandidateParcelInput(
            id=p.id,
            name=p.name,
            cost_crore=float(p.price_crore),
            expected_return_crore=round(float(p.price_crore) * (1.0 + float(p.projected_return_pct) / 100.0), 4),
            area_acres=float(p.area_acres),
            zone_type=getattr(p, "zone_type", "Commercial IT"),
        )
        for p in parcels
    ]
    
    print("Catalog Parcel Costs:")
    for p in sorted(candidate_inputs, key=lambda x: x.cost_crore):
        print(f"  {p.name:<25}: Cost = ₹{p.cost_crore:.2f} Cr, Return = ₹{p.expected_return_crore:.2f} Cr")
    
    budgets = [8.7, 8.8, 8.9, 9.0]
    seeds = [42, 100, 2026, 777]

    print("\n" + "="*105)
    print(f"{'Budget':<8} | {'Seed':<6} | {'Exact MILP':<20} | {'QAOA Best Feasible':<25} | {'QAOA Most Frequent':<25}")
    print("="*105)

    for b in budgets:
        # 1. Exact Classical Solution via HiGHS
        c_lin = np.array([-p.expected_return_crore for p in candidate_inputs], dtype=float)
        A_ub = np.array([[p.cost_crore for p in candidate_inputs]], dtype=float)
        b_ub = np.array([b], dtype=float)
        milp = HiGHSMILPSolver()
        milp_sol = milp.solve_linear_problem(c=c_lin, A_ub=A_ub, b_ub=b_ub)
        exact_sel = [candidate_inputs[i].name for i in range(len(candidate_inputs)) if milp_sol.optimal_vector[i] == 1]
        exact_str = f"{len(exact_sel)} parcels: {', '.join(exact_sel)}" if exact_sel else "0 parcels (Cost: ₹0.0 Cr)"

        for s in seeds:
            req = LandPortfolioOptimizationRequest(
                all_parcels=True,
                budget_crore=b,
                qaoa_depth_p=2,
                qaoa_shots=2048,
                seed=s,
                include_classical=False,
            )
            res = QuantumLandPortfolioOptimizer.execute_workflow(req)
            
            # QAOA decoded
            q_sel = [p.name for p in res.qaoa_solution.selected_parcels]
            q_cost = res.qaoa_solution.total_cost_crore
            q_feas = res.qaoa_solution.is_budget_feasible
            q_str = f"{len(q_sel)} parcels (₹{q_cost:.1f}Cr)" if q_sel else "0 parcels (₹0.0Cr)"
            if not q_feas:
                q_str += " [INFEASIBLE!]"

            # Check most frequent measurement
            top_m = res.measurement_distribution[0] if res.measurement_distribution else {}
            top_bstr = top_m.get("bitstring", "") if isinstance(top_m, dict) else getattr(top_m, "bitstring", "")
            top_sel_indices = [i for i in range(min(8, len(top_bstr))) if top_bstr[i] == '1']
            top_cost = sum(candidate_inputs[i].cost_crore for i in top_sel_indices)
            top_feas = top_cost <= b + 1e-6
            top_str = f"{len(top_sel_indices)} parcels (₹{top_cost:.1f}Cr) {'[F]' if top_feas else '[INF]'}"

            print(f"₹{b:<7.1f} | {s:<6} | {exact_str:<20} | {q_str:<25} | {top_str:<25}")

if __name__ == "__main__":
    audit_boundary()
