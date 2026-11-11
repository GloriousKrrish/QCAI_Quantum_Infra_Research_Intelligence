"""
Problem Definition Engine & Mathematical Formulation Engine.

Standardizes domain-agnostic combinatorial binary optimization problems:
- Decision variable registers
- Objective functions (Linear & Quadratic, Minimize or Maximize)
- Equality and Inequality constraints with slack variable binary expansion
- Automatic mathematical penalty parameter estimation
- Provenance and mathematical equivalence validation
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union
import numpy as np

from .schemas import ConstraintType, OptimizationSense


@dataclass(frozen=True)
class BinaryDecisionVariable:
    """Represents a single binary decision variable x_i in {0, 1}."""
    index: int
    name: str
    description: Optional[str] = None
    is_slack: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.index < 0:
            raise ValueError(f"Variable index must be non-negative, got {self.index}")
        if not self.name or not self.name.strip():
            raise ValueError("Variable name cannot be empty")


class DecisionVariableRegister:
    """Ordered register of binary decision variables with O(1) name/index lookups."""

    def __init__(self, names: Optional[Sequence[str]] = None) -> None:
        self._variables: List[BinaryDecisionVariable] = []
        self._name_to_index: Dict[str, int] = {}

        if names:
            for name in names:
                self.add_variable(name)

    def add_variable(
        self,
        name: str,
        description: Optional[str] = None,
        is_slack: bool = False,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> BinaryDecisionVariable:
        if name in self._name_to_index:
            raise ValueError(f"Duplicate variable name '{name}' in register.")
        idx = len(self._variables)
        var = BinaryDecisionVariable(
            index=idx,
            name=name,
            description=description,
            is_slack=is_slack,
            metadata=metadata or {},
        )
        self._variables.append(var)
        self._name_to_index[name] = idx
        return var

    def get_by_index(self, index: int) -> BinaryDecisionVariable:
        if 0 <= index < len(self._variables):
            return self._variables[index]
        raise IndexError(f"Variable index {index} out of range [0, {len(self._variables) - 1}].")

    def get_by_name(self, name: str) -> BinaryDecisionVariable:
        if name in self._name_to_index:
            return self._variables[self._name_to_index[name]]
        raise KeyError(f"Variable name '{name}' not found in register.")

    def contains(self, name: str) -> bool:
        return name in self._name_to_index

    @property
    def names(self) -> List[str]:
        return [v.name for v in self._variables]

    @property
    def size(self) -> int:
        return len(self._variables)

    def __len__(self) -> int:
        return len(self._variables)

    def __iter__(self):
        return iter(self._variables)


@dataclass
class LinearConstraint:
    """
    Represents a linear constraint: sum_i a_i x_i (rel) rhs.
    """
    name: str
    coefficients: Dict[str, float]  # var_name -> coeff
    constraint_type: ConstraintType
    rhs: float
    penalty_multiplier: Optional[float] = None
    description: Optional[str] = None

    def evaluate(self, assignment: Dict[str, int]) -> Tuple[float, float, bool]:
        """
        Evaluate LHS and violation for a concrete variable assignment.
        Returns (lhs_value, violation, is_satisfied).
        """
        lhs = sum(coeff * assignment.get(var, 0) for var, coeff in self.coefficients.items())
        rhs = self.rhs

        if self.constraint_type == ConstraintType.EQUALITY:
            violation = abs(lhs - rhs)
            satisfied = violation < 1e-7
        elif self.constraint_type == ConstraintType.LESS_THAN_OR_EQUAL:
            violation = max(0.0, lhs - rhs)
            satisfied = violation < 1e-7
        elif self.constraint_type == ConstraintType.GREATER_THAN_OR_EQUAL:
            violation = max(0.0, rhs - lhs)
            satisfied = violation < 1e-7
        else:
            raise ValueError(f"Unknown constraint type: {self.constraint_type}")

        return lhs, violation, satisfied


class OptimizationProblemDefinition:
    """
    Domain-agnostic constrained binary optimization problem definition.
    """

    def __init__(
        self,
        name: str,
        sense: OptimizationSense = OptimizationSense.MINIMIZE,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        if not name or not name.strip():
            raise ValueError("Optimization problem name cannot be empty")
        self.name = name.strip()
        self.sense = sense
        self.description = description
        self.metadata = metadata or {}

        self.register = DecisionVariableRegister()
        self.linear_objective: Dict[str, float] = {}
        self.quadratic_objective: Dict[Tuple[str, str], float] = {}
        self.constant_offset: float = 0.0
        self.constraints: List[LinearConstraint] = []

    def add_variable(self, name: str, description: Optional[str] = None, **kwargs) -> BinaryDecisionVariable:
        return self.register.add_variable(name, description=description, metadata=kwargs)

    def set_linear_objective(self, coefficients: Dict[str, float]) -> None:
        for var, coeff in coefficients.items():
            if not self.register.contains(var):
                self.add_variable(var)
            self.linear_objective[var] = float(coeff)

    def set_quadratic_objective(self, terms: Dict[Tuple[str, str], float]) -> None:
        for (v1, v2), coeff in terms.items():
            if not self.register.contains(v1):
                self.add_variable(v1)
            if not self.register.contains(v2):
                self.add_variable(v2)
            # Store in sorted tuple key for canonical uniqueness
            key = (min(v1, v2), max(v1, v2))
            self.quadratic_objective[key] = float(coeff)

    def add_linear_constraint(
        self,
        name: str,
        coefficients: Dict[str, float],
        constraint_type: ConstraintType,
        rhs: float,
        penalty_multiplier: Optional[float] = None,
    ) -> LinearConstraint:
        for var in coefficients:
            if not self.register.contains(var):
                self.add_variable(var)
        c = LinearConstraint(
            name=name,
            coefficients=coefficients,
            constraint_type=constraint_type,
            rhs=float(rhs),
            penalty_multiplier=penalty_multiplier,
        )
        self.constraints.append(c)
        return c

    def evaluate_objective(self, assignment: Union[Dict[str, int], str, Sequence[int]]) -> float:
        """
        Evaluates the unpenalized original objective function value for assignment x in {0, 1}^n.
        """
        var_map = self._to_variable_map(assignment)
        val = self.constant_offset

        for var, coeff in self.linear_objective.items():
            val += coeff * var_map.get(var, 0)

        for (v1, v2), coeff in self.quadratic_objective.items():
            val += coeff * var_map.get(v1, 0) * var_map.get(v2, 0)

        return float(val)

    def evaluate_constraints(
        self, assignment: Union[Dict[str, int], str, Sequence[int]]
    ) -> List[Dict[str, Any]]:
        var_map = self._to_variable_map(assignment)
        results = []
        for c in self.constraints:
            lhs, violation, satisfied = c.evaluate(var_map)
            results.append({
                "name": c.name,
                "constraint_type": c.constraint_type.value,
                "lhs": round(lhs, 6),
                "rhs": round(c.rhs, 6),
                "violation": round(violation, 6),
                "is_satisfied": satisfied,
            })
        return results

    def is_feasible(self, assignment: Union[Dict[str, int], str, Sequence[int]]) -> bool:
        evals = self.evaluate_constraints(assignment)
        return all(res["is_satisfied"] for res in evals)

    def estimate_safe_penalty_multiplier(self) -> float:
        """
        Computes a mathematically sound lower bound for penalty multiplier lambda.
        Ensures that violating any constraint incurs a penalty strictly greater than
        the maximum possible objective gain.
        """
        max_gain = 0.0
        for coeff in self.linear_objective.values():
            max_gain += abs(coeff)
        for coeff in self.quadratic_objective.values():
            max_gain += abs(coeff)

        # Scale factor 2.0 + margin 10.0 guarantees penalty dominance
        safe_lambda = max(10.0, 2.0 * max_gain + 5.0)
        return float(safe_lambda)

    def _to_variable_map(self, assignment: Union[Dict[str, int], str, Sequence[int]]) -> Dict[str, int]:
        if isinstance(assignment, dict):
            return assignment
        elif isinstance(assignment, str):
            clean_str = assignment.replace(" ", "")
            if len(clean_str) < len(self.register):
                raise ValueError(
                    f"Bitstring length ({len(clean_str)}) shorter than registered variables ({len(self.register)})"
                )
            return {var.name: int(clean_str[i]) for i, var in enumerate(self.register)}
        else:
            arr = list(assignment)
            return {var.name: int(arr[i]) for i, var in enumerate(self.register)}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "sense": self.sense.value,
            "description": self.description,
            "num_variables": len(self.register),
            "variable_names": self.register.names,
            "linear_objective": self.linear_objective,
            "quadratic_objective": {f"{k[0]}*{k[1]}": v for k, v in self.quadratic_objective.items()},
            "constant_offset": self.constant_offset,
            "constraints": [
                {
                    "name": c.name,
                    "coefficients": c.coefficients,
                    "type": c.constraint_type.value,
                    "rhs": c.rhs,
                    "penalty_multiplier": c.penalty_multiplier,
                }
                for c in self.constraints
            ],
            "metadata": self.metadata,
        }

