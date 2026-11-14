"""
QUBO Compiler.

Compiles an OptimizationProblemDefinition into a canonical QUBOModel:
    min x^T Q x + offset
Features:
- Objective sense handling (MINIMIZE or MAXIMIZE with auto-negation)
- Quadratic equality penalty compilation: lambda * (sum a_i x_i - b)^2
- Inequality constraint slack expansion: binary decomposition into powers of 2
- Automated penalty coefficient synthesis
- Provenance ledger and mathematical equivalence tracking
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

from backend.app.engines.optimization.qubo.qubo_model import QUBOModel
from .schemas import ConstraintType, OptimizationSense
from .problem_interface import OptimizationProblemDefinition, DecisionVariableRegister


class QUBOCompiler:
    """
    Translates an abstract constrained optimization problem into a QUBOModel.
    """

    @classmethod
    def compile(
        cls,
        problem: OptimizationProblemDefinition,
        default_penalty_multiplier: Optional[float] = None,
    ) -> Tuple[QUBOModel, Dict[str, Any]]:
        """
        Compiles the problem definition into a canonical QUBO matrix.
        Returns:
            (qubo_model, compilation_metadata)
        """
        # Determine global safe penalty multiplier if not specified on constraints
        auto_penalty = problem.estimate_safe_penalty_multiplier()
        base_multiplier = default_penalty_multiplier or auto_penalty

        # Step 1: Initialize augmented variable register (original variables + slacks)
        augmented_register = DecisionVariableRegister(problem.register.names)
        slack_variable_map: Dict[str, List[Tuple[str, float]]] = {}  # constraint_name -> [(slack_var, coeff)]

        # Step 2: Expand inequality constraints into equality constraints using binary slacks
        compiled_equalities: List[Tuple[str, Dict[str, float], float, float]] = []  # (name, coeffs, rhs, lambda)

        for c in problem.constraints:
            penalty = c.penalty_multiplier if c.penalty_multiplier is not None else base_multiplier

            if c.constraint_type == ConstraintType.EQUALITY:
                compiled_equalities.append((c.name, dict(c.coefficients), c.rhs, penalty))

            elif c.constraint_type == ConstraintType.LESS_THAN_OR_EQUAL:
                # sum a_i x_i <= b
                min_lhs = sum(min(0.0, coeff) for coeff in c.coefficients.values())
                max_lhs = sum(max(0.0, coeff) for coeff in c.coefficients.values())

                # Mathematical Presolve: If available budget >= sum of all positive asset costs,
                # the constraint can never be violated by any binary selection. It is redundant.
                # Omitting redundant constraints preserves exact feasibility while avoiding
                # adding useless slack qubits and artificial energy distortions.
                if c.rhs >= max_lhs and min_lhs >= 0:
                    slack_variable_map[c.name] = []
                    continue

                # Slack S = b - sum a_i x_i in [0, max_slack]
                max_slack = int(math.ceil(max(1.0, c.rhs - min_lhs)))
                frac_weights = cls._detect_fractional_slack_weights(list(c.coefficients.values()) + [c.rhs])

                slack_coeffs = cls._binary_slack_expansion(
                    prefix=f"slack_{c.name}",
                    max_slack=max_slack,
                    register=augmented_register,
                    fractional_weights=frac_weights,
                )
                slack_variable_map[c.name] = slack_coeffs

                # sum a_i x_i + sum w_k s_k = b
                augmented_coeffs = dict(c.coefficients)
                for s_name, s_weight in slack_coeffs:
                    augmented_coeffs[s_name] = s_weight
                compiled_equalities.append((c.name, augmented_coeffs, c.rhs, penalty))

            elif c.constraint_type == ConstraintType.GREATER_THAN_OR_EQUAL:
                # sum a_i x_i >= b  <=>  sum a_i x_i - sum w_k s_k = b
                max_lhs = sum(max(0.0, coeff) for coeff in c.coefficients.values())
                max_slack = int(math.ceil(max(1.0, max_lhs - c.rhs)))
                frac_weights = cls._detect_fractional_slack_weights(list(c.coefficients.values()) + [c.rhs])

                slack_coeffs = cls._binary_slack_expansion(
                    prefix=f"slack_{c.name}",
                    max_slack=max_slack,
                    register=augmented_register,
                    fractional_weights=frac_weights,
                )
                slack_variable_map[c.name] = slack_coeffs

                augmented_coeffs = dict(c.coefficients)
                for s_name, s_weight in slack_coeffs:
                    augmented_coeffs[s_name] = -s_weight  # subtracted slack
                compiled_equalities.append((c.name, augmented_coeffs, c.rhs, penalty))

        # Total augmented dimension
        N = len(augmented_register)
        Q = np.zeros((N, N), dtype=np.float64)
        offset = float(problem.constant_offset)

        # Step 3: Compile Original Objective
        # If maximizing, negate objective since QUBO strictly minimizes
        sense_mult = -1.0 if problem.sense == OptimizationSense.MAXIMIZE else 1.0

        for var, coeff in problem.linear_objective.items():
            idx = augmented_register.get_by_name(var).index
            Q[idx, idx] += sense_mult * coeff

        for (v1, v2), coeff in problem.quadratic_objective.items():
            i1 = augmented_register.get_by_name(v1).index
            i2 = augmented_register.get_by_name(v2).index
            if i1 == i2:
                Q[i1, i1] += sense_mult * coeff
            else:
                # Store symmetric / upper triangular
                row, col = min(i1, i2), max(i1, i2)
                Q[row, col] += sense_mult * coeff

        # Step 4: Compile Constraint Penalties
        # Penalty for sum a_i x_i = b is: lambda * (sum a_i x_i - b)^2
        # (sum a_i x_i - b)^2 = sum_i a_i^2 x_i + 2 sum_{i<j} a_i a_j x_i x_j - 2b sum_i a_i x_i + b^2
        penalties_used: Dict[str, float] = {}

        for c_name, coeffs, b, lam in compiled_equalities:
            penalties_used[c_name] = lam
            offset += lam * (b ** 2)

            vars_in_c = list(coeffs.keys())
            for i, vi in enumerate(vars_in_c):
                ai = coeffs[vi]
                idx_i = augmented_register.get_by_name(vi).index
                # Linear diagonal term: lambda * (ai^2 - 2 * b * ai)
                Q[idx_i, idx_i] += lam * (ai ** 2 - 2.0 * b * ai)

                # Quadratic off-diagonal term: 2 * lambda * ai * aj
                for j in range(i + 1, len(vars_in_c)):
                    vj = vars_in_c[j]
                    aj = coeffs[vj]
                    idx_j = augmented_register.get_by_name(vj).index
                    row, col = min(idx_i, idx_j), max(idx_i, idx_j)
                    Q[row, col] += 2.0 * lam * ai * aj

        # Canonicalize to symmetric form
        Q_sym = (Q + Q.T) / 2.0

        # Construct QUBOModel
        qubo_model = QUBOModel(
            matrix=Q_sym,
            offset=offset,
            variable_names=augmented_register.names,
            problem_name=problem.name,
            metadata={
                "source_problem": problem.name,
                "original_variables_count": len(problem.register),
                "slack_variables_count": N - len(problem.register),
                "optimization_sense": problem.sense.value,
                "penalties_applied": penalties_used,
            },
        )

        compilation_meta = {
            "num_decision_variables": len(problem.register),
            "num_slack_variables": N - len(problem.register),
            "total_qubits": N,
            "variable_order": augmented_register.names,
            "slack_variables": {k: [s[0] for s in v] for k, v in slack_variable_map.items()},
            "penalties_applied": penalties_used,
            "constant_offset": offset,
        }

        return qubo_model, compilation_meta

    @staticmethod
    def _detect_fractional_slack_weights(values: List[float]) -> Optional[List[float]]:
        """
        Return sub-unit binary slack weights when a constraint includes non-integer numbers.
        Uses [0.5, 0.2, 0.2, 0.1] for tenth-precision financial values so every 0.1 Cr
        remainder is represented with zero discretization error.
        """
        if all(abs(float(v) - round(float(v))) < 1e-6 for v in values):
            return None
        if all(abs(float(v) * 10.0 - round(float(v) * 10.0)) < 1e-4 for v in values):
            return [0.5, 0.2, 0.2, 0.1]
        return [0.5, 0.25, 0.125]

    @staticmethod
    def _binary_slack_expansion(
        prefix: str,
        max_slack: int,
        register: DecisionVariableRegister,
        fractional_weights: Optional[List[float]] = None,
    ) -> List[Tuple[str, float]]:
        """
        Decomposes an upper bound into powers of 2 binary variables (plus optional sub-unit bits):
        S = sum_{k=0}^{K-1} 2^k s_k + R * s_K (+ fractional bits).
        """
        if max_slack <= 0 and not fractional_weights:
            return []

        weights: List[float] = []
        current = 1
        rem = max_slack

        while current <= rem:
            weights.append(float(current))
            rem -= current
            current *= 2

        if rem > 0:
            weights.append(float(rem))

        if fractional_weights:
            weights.extend(fractional_weights)

        result: List[Tuple[str, float]] = []
        for idx, w in enumerate(weights):
            var_name = f"{prefix}_{idx}"
            register.add_variable(
                var_name,
                description=f"Slack variable with weight {w}",
                is_slack=True,
            )
            result.append((var_name, w))

        return result

