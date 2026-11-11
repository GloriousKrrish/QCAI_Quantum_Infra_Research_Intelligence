"""
kernel_cache.py - Pairwise Quantum Kernel Evaluation Cache.

Caches pairwise fidelity calculations K(x_i, x_j) to avoid duplicate circuit
evaluations across training iterations, validation passes, and inference queries.
"""

from __future__ import annotations
from typing import Dict, Tuple, Optional, Any
import numpy as np


class KernelCache:
    """
    In-memory symmetric cache for pairwise quantum kernel fidelities.
    """

    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self._cache: Dict[Tuple, float] = {}
        self.hits = 0
        self.misses = 0

    def make_key(
        self,
        x1: np.ndarray,
        x2: np.ndarray,
        config_hash: str = "",
        symmetric: bool = True,
    ) -> Tuple:
        """
        Creates hashable tuple key from input vectors rounded to numerical precision.
        If symmetric, orders vectors canonically so K(x1, x2) == K(x2, x1).
        """
        t1 = tuple(np.round(np.asarray(x1, dtype=float).ravel(), decimals=6))
        t2 = tuple(np.round(np.asarray(x2, dtype=float).ravel(), decimals=6))

        if symmetric:
            if t1 > t2:
                t1, t2 = t2, t1
        return (t1, t2, config_hash)

    def get(self, key: Tuple) -> Optional[float]:
        if not self.enabled:
            return None
        if key in self._cache:
            self.hits += 1
            return self._cache[key]
        self.misses += 1
        return None

    def put(self, key: Tuple, value: float) -> None:
        if self.enabled:
            self._cache[key] = float(value)

    def clear(self) -> None:
        self._cache.clear()
        self.hits = 0
        self.misses = 0

    @property
    def size(self) -> int:
        return len(self._cache)

    def get_stats(self) -> Dict[str, Any]:
        total = self.hits + self.misses
        hit_ratio = float(self.hits / total) if total > 0 else 0.0
        return {
            "cached_entries": len(self._cache),
            "hits": self.hits,
            "misses": self.misses,
            "hit_ratio": hit_ratio,
        }

