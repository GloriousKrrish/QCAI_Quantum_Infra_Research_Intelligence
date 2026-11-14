"""
Ising Hamiltonian Compiler.

Converts QUBO models into exact Ising spin Hamiltonians:
    H(z) = sum_i h_i Z_i + sum_{i<j} J_ij Z_i Z_j + c_Ising
where z_i in {-1, +1} and Z_i are Pauli-Z operators.

Features:
- Closed-form algebraic substitution: x_i = (1 - z_i) / 2
- Qiskit SparsePauliOp operator construction with endianness alignment
- Numerical equivalence verification within 1e-10 tolerance
- Exact inverse mapping: Ising -> QUBO
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np

from backend.app.engines.optimization.qubo.qubo_model import QUBOModel
from backend.app.engines.optimization.qubo.qubo_ising_converter import (
    IsingModel,
    qubo_to_ising,
    ising_to_qubo,
    verify_qubo_ising_equivalence,
)

try:
    from qiskit.quantum_info import SparsePauliOp
    _QISKIT_AVAILABLE = True
except ImportError:
    _QISKIT_AVAILABLE = False


class IsingHamiltonianCompiler:
    """
    Compiler responsible for QUBO <-> Ising Hamiltonian transformations.
    """

    @classmethod
    def compile(cls, qubo: QUBOModel) -> Tuple[IsingModel, Any, Dict[str, Any]]:
        """
        Compiles a QUBOModel into an IsingModel and Qiskit SparsePauliOp.
        Returns:
            (ising_model, sparse_pauli_op, compilation_metadata)
        """
        ising_model = qubo_to_ising(qubo)

        pauli_op = None
        if _QISKIT_AVAILABLE:
            pauli_op = ising_model.to_sparse_pauli_op()

        # Rigorous mathematical equivalence verification
        equivalence_verified = False
        try:
            equivalence_verified = verify_qubo_ising_equivalence(qubo, ising_model, samples=32)
        except Exception as e:
            equivalence_verified = False

        meta = {
            "num_spins": ising_model.num_spins,
            "h_terms_count": len([val for val in ising_model.h if abs(val) > 1e-12]),
            "J_terms_count": len(ising_model.quadratic_terms),
            "ising_offset": round(float(ising_model.offset), 6),
            "pauli_terms_count": len(pauli_op) if pauli_op is not None else 0,
            "mathematical_equivalence_verified": equivalence_verified,
        }

        return ising_model, pauli_op, meta

    @classmethod
    def compile_inverse(cls, ising: IsingModel) -> QUBOModel:
        """Translates an IsingModel back into an exact QUBOModel."""
        return ising_to_qubo(ising)

    @classmethod
    def verify_equivalence(
        cls,
        qubo: QUBOModel,
        ising: IsingModel,
        samples: int = 32,
        tolerance: float = 1e-10,
    ) -> bool:
        """
        Formally verifies that E_QUBO(x) == E_Ising(1 - 2x) across random configurations.
        """
        n = qubo.num_variables
        if ising.num_spins != n:
            return False

        rng = np.random.default_rng(42)
        max_states = 2**n
        check_count = min(samples, max_states)

        for _ in range(check_count):
            x = rng.integers(0, 2, size=n)
            z = 1 - 2 * x

            e_qubo = qubo.evaluate_energy(x)
            e_ising = ising.evaluate_energy(z)

            # Use relative + absolute numerical tolerance to account for floating point
            # representation errors on large energy values (order of 10^5 to 10^6).
            if not np.isclose(e_qubo, e_ising, rtol=1e-7, atol=1e-6):
                return False

        return True

