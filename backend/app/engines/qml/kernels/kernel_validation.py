"""
kernel_validation.py - Mathematical Validation & PSD Verification for Quantum Kernels.

Scientific Rigor & Requirements:
1. An ideal noiseless quantum fidelity Gram matrix is mathematically symmetric
   positive semi-definite (PSD): K = K^T and x^T K x ≥ 0 for all x.
2. In finite-shot simulation, shot noise can cause small negative eigenvalues
   (λ_min < 0) or slight statistical asymmetry.
3. Strict Engineering Rule: Never silently force a matrix to be PSD without
   transparently reporting original eigenvalues and explicitly logging any correction.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
import numpy as np


@dataclass
class KernelValidationReport:
    """Rigorous audit report of kernel matrix mathematical properties."""
    is_valid: bool
    is_symmetric: bool
    symmetry_error: float
    diagonal_min: float
    diagonal_max: float
    diagonal_valid: bool
    is_psd: bool
    min_eigenvalue: float
    max_eigenvalue: float
    condition_number: Optional[float]
    correction_applied: bool = False
    min_eigenvalue_after_correction: Optional[float] = None
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "is_symmetric": self.is_symmetric,
            "symmetry_error": round(float(self.symmetry_error), 7),
            "diagonal_min": round(float(self.diagonal_min), 6),
            "diagonal_max": round(float(self.diagonal_max), 6),
            "diagonal_valid": self.diagonal_valid,
            "is_psd": self.is_psd,
            "min_eigenvalue": round(float(self.min_eigenvalue), 7),
            "max_eigenvalue": round(float(self.max_eigenvalue), 7),
            "condition_number": round(float(self.condition_number), 3) if self.condition_number else None,
            "correction_applied": self.correction_applied,
            "min_eigenvalue_after_correction": (
                round(float(self.min_eigenvalue_after_correction), 7)
                if self.min_eigenvalue_after_correction is not None
                else None
            ),
            "warnings": self.warnings,
        }


class KernelValidator:
    """
    Validates structural, numerical, and spectral properties of kernel matrices.
    """

    DEFAULT_PSD_TOLERANCE = 1e-5
    DEFAULT_DIAG_TOLERANCE = 0.05  # Allows for shot noise in finite sampling

    @classmethod
    def validate(
        cls,
        matrix: np.ndarray,
        is_training: bool = True,
        psd_tolerance: float = DEFAULT_PSD_TOLERANCE,
    ) -> KernelValidationReport:
        """
        Conducts forensic mathematical audit on kernel matrix.
        """
        K = np.asarray(matrix, dtype=float)
        warnings: List[str] = []

        # 1. Finite check
        if not np.all(np.isfinite(K)):
            return KernelValidationReport(
                is_valid=False,
                is_symmetric=False,
                symmetry_error=float("inf"),
                diagonal_min=0.0,
                diagonal_max=0.0,
                diagonal_valid=False,
                is_psd=False,
                min_eigenvalue=-float("inf"),
                max_eigenvalue=float("inf"),
                condition_number=None,
                warnings=["Matrix contains non-finite values (NaN or Inf)."],
            )

        # 2. Dimensions check
        nrows, ncols = K.shape

        # For test/inference matrices (N_test x N_train), symmetry and PSD do not apply
        if not is_training or nrows != ncols:
            # Check bounds [0, 1]
            min_val = float(np.min(K))
            max_val = float(np.max(K))
            if min_val < -1e-6 or max_val > 1.0 + 1e-6:
                warnings.append(f"Inference kernel elements exceed [0, 1]: min={min_val:.4f}, max={max_val:.4f}")

            return KernelValidationReport(
                is_valid=len(warnings) == 0,
                is_symmetric=False,
                symmetry_error=0.0,
                diagonal_min=0.0,
                diagonal_max=0.0,
                diagonal_valid=True,
                is_psd=True,
                min_eigenvalue=0.0,
                max_eigenvalue=0.0,
                condition_number=None,
                warnings=warnings,
            )

        # 3. Training Gram Matrix: Symmetry check
        sym_diff = np.abs(K - K.T)
        max_sym_err = float(np.max(sym_diff))
        is_symmetric = max_sym_err <= 1e-5
        if not is_symmetric:
            warnings.append(f"Gram matrix is asymmetric (max discrepancy: {max_sym_err:.6e}).")

        # 4. Diagonal check (K_ii ≈ 1.0)
        diag = np.diag(K)
        d_min = float(np.min(diag))
        d_max = float(np.max(diag))
        diag_valid = bool(abs(d_min - 1.0) <= cls.DEFAULT_DIAG_TOLERANCE and abs(d_max - 1.0) <= cls.DEFAULT_DIAG_TOLERANCE)
        if not diag_valid:
            warnings.append(f"Diagonal elements deviate from 1.0: min={d_min:.4f}, max={d_max:.4f}.")

        # 5. Eigenvalue spectrum
        # Use eigh for symmetric matrices
        eigenvalues = np.linalg.eigvalsh((K + K.T) / 2.0)
        min_eig = float(np.min(eigenvalues))
        max_eig = float(np.max(eigenvalues))

        is_psd = min_eig >= -psd_tolerance
        if not is_psd:
            warnings.append(
                f"Kernel matrix has negative eigenvalues: λ_min={min_eig:.6e} < -{psd_tolerance}. "
                f"This can arise from finite-shot sampling noise or non-Mercer kernels."
            )

        # Condition number
        cond = None
        if min_eig > 1e-8:
            cond = float(max_eig / min_eig)

        is_valid = is_symmetric and diag_valid and is_psd

        return KernelValidationReport(
            is_valid=is_valid,
            is_symmetric=is_symmetric,
            symmetry_error=max_sym_err,
            diagonal_min=d_min,
            diagonal_max=d_max,
            diagonal_valid=diag_valid,
            is_psd=is_psd,
            min_eigenvalue=min_eig,
            max_eigenvalue=max_eig,
            condition_number=cond,
            warnings=warnings,
        )

    @classmethod
    def regularize_psd(
        cls,
        matrix: np.ndarray,
        epsilon: float = 1e-5,
    ) -> Tuple[np.ndarray, KernelValidationReport]:
        """
        Explicitly projects matrix to Positive Semi-Definite cone via spectral clipping.
        Preserves original report and logs the exact shift applied.
        """
        K = np.asarray(matrix, dtype=float).copy()
        initial_report = cls.validate(K, is_training=True)

        if initial_report.is_psd and initial_report.is_symmetric:
            return K, initial_report

        # 1. Symmetrize explicitly
        K_sym = (K + K.T) / 2.0

        # 2. Spectral decomposition
        eigvals, eigvecs = np.linalg.eigh(K_sym)

        # 3. Clip negative eigenvalues to epsilon
        clipped_eigvals = np.maximum(eigvals, epsilon)

        # 4. Reconstruct K_proj = V * Λ_clipped * V^T
        K_proj = np.dot(eigvecs, np.dot(np.diag(clipped_eigvals), eigvecs.T))

        # 5. Re-normalize diagonal to exactly 1.0
        diag_sqrt = np.sqrt(np.diag(K_proj))
        K_proj = K_proj / np.outer(diag_sqrt, diag_sqrt)

        post_report = cls.validate(K_proj, is_training=True)
        post_report.correction_applied = True
        post_report.min_eigenvalue_after_correction = post_report.min_eigenvalue
        post_report.warnings = initial_report.warnings + [
            f"Explicit PSD projection applied: clipped λ_min from {initial_report.min_eigenvalue:.6e} to {post_report.min_eigenvalue:.6e}."
        ]

        return K_proj, post_report

    # Backward-compatible alias
    apply_psd_correction = regularize_psd
