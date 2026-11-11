"""
alignment.py - Quantum Kernel-Target Alignment and Spectral Expressivity Analysis.

Mathematical Formulation:
Kernel-Target Alignment (Cristianini et al., NIPS 2001; Cortes et al., JMLR 2012):
Given a Gram matrix K ∈ R^(N × N) and binary labels y ∈ {-1, +1}^N, the ideal
rank-1 target kernel is:
    Y = y y^T

The Frobenius inner product is:
    <K, Y>_F = Tr(K Y) = y^T K y

The normalized Kernel-Target Alignment is:
    A(K, Y) = <K, Y>_F / ( ||K||_F ||Y||_F )
            = ( y^T K y ) / ( N * sqrt( ∑_{i, j} K_ij^2 ) ) ∈ [-1, +1]

Key Insights & Limitations:
1. Kernel Alignment: Quantifies how well the geometric distances induced in
   quantum Hilbert space align with class separation. Higher alignment often
   correlates with higher SVM generalization accuracy.
2. Kernel Concentration: As qubit count n increases with high circuit depth,
   Haar-random or over-parameterized quantum feature states suffer from
   exponential concentration of measure: K(x_i, x_j) → 0 for all i ≠ j.
   The Gram matrix collapses to the identity matrix I_N, precluding learning.
3. Expressivity vs Generalization: A quantum feature map with higher expressivity
   is NOT inherently superior; excessive expressivity exacerbates kernel
   concentration and overfitting.
"""

from __future__ import annotations
from typing import Dict, Any, Optional, Tuple
import numpy as np


def compute_kernel_target_alignment(
    K: np.ndarray,
    y: np.ndarray,
) -> float:
    """
    Computes normalized Frobenius kernel-target alignment A(K, Y) ∈ [-1, +1].
    """
    K_mat = np.asarray(K, dtype=float)
    y_vec = np.asarray(y)
    N = len(y_vec)

    if N < 2:
        return 0.0

    # Map labels to {-1, +1} if binary {0, 1}
    classes = np.unique(y_vec)
    if len(classes) == 2:
        y_b = np.where(y_vec == classes[1], 1.0, -1.0)
        Y = np.outer(y_b, y_b)
    else:
        # Multi-class target kernel: Y_ij = +1 if y_i == y_j else -1 / (C - 1)
        C = len(classes)
        Y = np.zeros((N, N), dtype=float)
        for i in range(N):
            for j in range(N):
                Y[i, j] = 1.0 if y_vec[i] == y_vec[j] else (-1.0 / max(1, C - 1))

    # Frobenius inner product: <K, Y>_F = sum_ij K_ij * Y_ij
    inner_KY = np.sum(K_mat * Y)
    norm_K = np.sqrt(np.sum(K_mat ** 2))
    norm_Y = np.sqrt(np.sum(Y ** 2))

    if norm_K < 1e-12 or norm_Y < 1e-12:
        return 0.0

    alignment = float(inner_KY / (norm_K * norm_Y))
    return max(-1.0, min(1.0, alignment))


def analyze_kernel_spectrum_and_concentration(K: np.ndarray) -> Dict[str, Any]:
    """
    Analyzes kernel spectral distribution and detects quantum kernel concentration.
    """
    K_mat = np.asarray(K, dtype=float)
    N = K_mat.shape[0]

    if N < 2:
        return {"off_diagonal_mean": 0.0, "is_concentrated": False}

    # Extract off-diagonal elements
    mask = ~np.eye(N, dtype=bool)
    off_diag = K_mat[mask]
    mean_off_diag = float(np.mean(off_diag))
    std_off_diag = float(np.std(off_diag))
    min_off_diag = float(np.min(off_diag))
    max_off_diag = float(np.max(off_diag))

    # Eigenvalues
    eigvals = np.linalg.eigvalsh((K_mat + K_mat.T) / 2.0)
    effective_rank = float(np.sum(eigvals > 1e-4))

    # Concentration check: if off-diagonal mean is near 0 with negligible variance
    is_concentrated = bool(mean_off_diag < 0.05 and std_off_diag < 0.02 and N >= 10)

    return {
        "samples": N,
        "mean_off_diagonal_fidelity": round(mean_off_diag, 5),
        "std_off_diagonal_fidelity": round(std_off_diag, 5),
        "min_off_diagonal": round(min_off_diag, 5),
        "max_off_diagonal": round(max_off_diag, 5),
        "effective_rank": int(effective_rank),
        "is_concentrated": is_concentrated,
        "concentration_warning": (
            "Kernel exhibits strong concentration: off-diagonal elements are near zero, "
            "indicating orthogonal state collapse (barren plateau analogue)."
            if is_concentrated
            else "Kernel spread is healthy and non-concentrated."
        ),
    }

