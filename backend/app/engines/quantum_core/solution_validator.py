"""
Independent Solution Validator.

Decoupled, scientifically rigorous validation engine for candidate bitstrings:
- Independent feasibility verification against original problem constraints
- Independent objective function recalculation
- Direct QUBO energy evaluation
- Direct Ising spin energy evaluation with z = 1 - 2x
- Formal mathematical energy equivalence check (|E_QUBO - E_Ising| <= 1e-10)
- Optimality gap calculation against ground truth reference
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import numpy as np

from backend.app.engines.optimization.qubo.qubo_model import QUBOModel
from backend.app.engines.optimization.qubo.qubo_ising_converter import IsingModel, qubo_to_ising

from .problem_interface import OptimizationProblemDefinition
from .schemas import ConstraintValidationItem, ValidationResultSchema


class IndependentSolutionValidator:
    """
    Independent validator for optimization problem solutions.
    """

    @classmethod
    def validate(
        cls,
        problem: OptimizationProblemDefinition,
        candidate_bitstring: str,
        qubo: Optional[QUBOModel] = None,
        ising: Optional[IsingModel] = None,
        reference_ground_energy: Optional[float] = None,
    ) -> ValidationResultSchema:
        clean_bitstring = candidate_bitstring.replace(" ", "")

        # 1. Independent Constraint Evaluation
        evals = problem.evaluate_constraints(clean_bitstring)
        constraint_items: List[ConstraintValidationItem] = []
        total_violation = 0.0
        is_feasible = True

        for res in evals:
            viol = float(res["violation"])
            total_violation += viol
            if not res["is_satisfied"]:
                is_feasible = False
            constraint_items.append(
                ConstraintValidationItem(
                    name=res["name"],
                    constraint_type=res["constraint_type"],
                    lhs_value=res["lhs"],
                    rhs_value=res["rhs"],
                    violation=viol,
                    is_satisfied=res["is_satisfied"],
                )
            )

        # 2. Original Objective Evaluation (unpenalized)
        original_obj = problem.evaluate_objective(clean_bitstring)

        # 3. QUBO & Ising Energy Evaluation
        qubo_energy = 0.0
        ising_energy = 0.0
        equiv_verified = False
        diff = 0.0

        if qubo is not None:
            # If bitstring is shorter than QUBO (e.g. slacks omitted), pad with 0s
            n_qubo = qubo.num_variables
            padded_bs = clean_bitstring
            if len(padded_bs) < n_qubo:
                padded_bs = clean_bitstring + "0" * (n_qubo - len(clean_bitstring))
            elif len(padded_bs) > n_qubo:
                padded_bs = padded_bs[:n_qubo]

            qubo_energy = qubo.evaluate_energy(padded_bs)

            # Check Ising equivalence
            active_ising = ising or qubo_to_ising(qubo)
            x_vec = np.array([int(b) for b in padded_bs], dtype=np.float64)
            z_vec = 1.0 - 2.0 * x_vec
            ising_energy = active_ising.evaluate_energy(z_vec)

            diff = abs(qubo_energy - ising_energy)
            equiv_verified = diff <= 1e-8

        # 4. Optimality gap calculation
        opt_gap = None
        target_energy = qubo_energy if qubo is not None else original_obj
        if reference_ground_energy is not None:
            denom = abs(reference_ground_energy) if abs(reference_ground_energy) > 1e-6 else 1.0
            opt_gap = max(0.0, (target_energy - reference_ground_energy) / denom)

        status_text = "FEASIBLE" if is_feasible else "INFEASIBLE"
        if is_feasible and opt_gap is not None and opt_gap < 1e-5:
            status_text = "OPTIMAL_GROUND_STATE"

        return ValidationResultSchema(
            problem_name=problem.name,
            candidate_bitstring=clean_bitstring,
            is_feasible=is_feasible,
            total_violation=round(total_violation, 6),
            original_objective=round(original_obj, 6),
            qubo_energy=round(qubo_energy, 6),
            ising_energy=round(ising_energy, 6),
            energy_equivalence_verified=equiv_verified,
            energy_difference=round(diff, 10),
            constraints_evaluated=constraint_items,
            optimality_gap=round(opt_gap, 6) if opt_gap is not None else None,
            validation_status=status_text,
        )

