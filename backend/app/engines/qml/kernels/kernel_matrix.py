"""
kernel_matrix.py - Quantum Gram Matrix and Inference Matrix Engine.

Constructs:
  1. Training Gram Matrix:
     K_train[i, j] = K(x_i, x_j) of shape (N_train, N_train)
     Exploits symmetry: K[j, i] = K[i, j] and K[i, i] = 1.0.
     Requires only N(N - 1) / 2 unique quantum circuit pair evaluations.
     
  2. Test Inference Matrix:
     K_test[i, j] = K(x_i^test, x_j^train) of shape (N_test, N_train)
     Asymmetric rectangular matrix consumed by scikit-learn SVC.predict.
"""

from __future__ import annotations
from typing import Dict, Any, Optional, Tuple, Callable
import time
import numpy as np

from .fidelity_kernel import QuantumFidelityKernel
from .kernel_validation import KernelValidator, KernelValidationReport


class KernelMatrixEngine:
    """
    Computes and manages quantum kernel matrices with safety limits and progress tracking.
    """

    MAX_SAFE_SAMPLES = 150  # Prevents runaway N^2 quantum CPU simulations

    def __init__(self, kernel: QuantumFidelityKernel):
        self.kernel = kernel

    def compute_train_matrix(
        self,
        X_train: np.ndarray,
        progress_callback: Optional[Callable[[int, int], None]] = None,
        regularize_if_needed: bool = False,
    ) -> Tuple[np.ndarray, KernelValidationReport, Dict[str, Any]]:
        """
        Computes symmetric positive semi-definite training Gram matrix.
        
        Returns:
          (K_train, validation_report, telemetry)
        """
        t0 = time.perf_counter()
        X = np.asarray(X_train, dtype=float)
        N = len(X)

        if N > self.MAX_SAFE_SAMPLES:
            raise ValueError(
                f"Sample count ({N}) exceeds MAX_SAFE_SAMPLES ({self.MAX_SAFE_SAMPLES}). "
                f"N^2 quantum kernel evaluation would require {N*(N+1)//2} circuits. "
                f"Please sub-sample dataset for interactive CPU simulation."
            )

        K = np.zeros((N, N), dtype=float)
        total_unique_pairs = (N * (N - 1)) // 2
        pairs_computed = 0

        # Diagonal entries are identically 1.0 (pure state self-overlap)
        np.fill_diagonal(K, 1.0)

        # Evaluate unique upper-triangular pairs
        initial_evals = self.kernel.circuit_evaluations_count
        for i in range(N):
            for j in range(i + 1, N):
                val = self.kernel.evaluate_pair(X[i], X[j])
                K[i, j] = val
                K[j, i] = val
                pairs_computed += 1
                if progress_callback and (pairs_computed % 20 == 0 or pairs_computed == total_unique_pairs):
                    progress_callback(pairs_computed, total_unique_pairs)

        circuits_executed = self.kernel.circuit_evaluations_count - initial_evals
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        # Validate Gram matrix
        if regularize_if_needed:
            K, report = KernelValidator.regularize_psd(K)
        else:
            report = KernelValidator.validate(K, is_training=True)

        telemetry = {
            "matrix_shape": list(K.shape),
            "samples": N,
            "unique_pairs_evaluated": pairs_computed,
            "circuit_evaluations": circuits_executed,
            "elapsed_ms": round(elapsed_ms, 2),
            "cache_stats": self.kernel.cache.get_stats(),
        }

        return K, report, telemetry

    def compute_test_matrix(
        self,
        X_test: np.ndarray,
        X_train: np.ndarray,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> Tuple[np.ndarray, KernelValidationReport, Dict[str, Any]]:
        """
        Computes rectangular inference matrix K_test[i, j] = K(x_i_test, x_j_train).
        Shape: (N_test, N_train).
        
        IMPORTANT: This matrix is asymmetric; every (i, j) pair is evaluated.
        """
        t0 = time.perf_counter()
        X_te = np.asarray(X_test, dtype=float)
        X_tr = np.asarray(X_train, dtype=float)
        N_te = len(X_te)
        N_tr = len(X_tr)

        K_test = np.zeros((N_te, N_tr), dtype=float)
        total_evals = N_te * N_tr
        evals_done = 0

        initial_circuits = self.kernel.circuit_evaluations_count
        for i in range(N_te):
            for j in range(N_tr):
                K_test[i, j] = self.kernel.evaluate_pair(X_te[i], X_tr[j])
                evals_done += 1
                if progress_callback and (evals_done % 25 == 0 or evals_done == total_evals):
                    progress_callback(evals_done, total_evals)

        circuits_executed = self.kernel.circuit_evaluations_count - initial_circuits
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        # Validate inference matrix
        report = KernelValidator.validate(K_test, is_training=False)

        telemetry = {
            "matrix_shape": list(K_test.shape),
            "n_test": N_te,
            "n_train": N_tr,
            "total_evaluations": total_evals,
            "circuit_evaluations": circuits_executed,
            "elapsed_ms": round(elapsed_ms, 2),
            "cache_stats": self.kernel.cache.get_stats(),
        }

        return K_test, report, telemetry

