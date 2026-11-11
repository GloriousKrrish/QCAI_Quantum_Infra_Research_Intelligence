"""
Phase 07.5 — Risk Scoring & Prioritization Engine.
Calculates 5x5 Likelihood x Impact severity matrices, categorizes risks into
standard severity tiers, computes residual post-mitigation scores, and ranks project exposures.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from .schemas import (
    EngineeringRiskRecord,
    EngineeringRiskRegister,
    RiskSeverityTier,
)

logger = logging.getLogger(__name__)


class RiskScoringEngine:
    """
    Standard 5x5 Likelihood x Impact engineering risk assessment engine.
    """

    @staticmethod
    def calculate_severity_score(likelihood: int, impact: int) -> int:
        """Score = Likelihood (1-5) * Impact (1-5)."""
        safe_l = max(1, min(5, int(likelihood)))
        safe_i = max(1, min(5, int(impact)))
        return safe_l * safe_i

    @staticmethod
    def get_severity_tier(score: int) -> RiskSeverityTier:
        """Map 1-25 score into standard institutional risk tier."""
        if score >= 20:
            return RiskSeverityTier.CRITICAL
        elif score >= 13:
            return RiskSeverityTier.HIGH
        elif score >= 7:
            return RiskSeverityTier.MODERATE
        else:
            return RiskSeverityTier.LOW

    def recalculate_record(
        self,
        risk: EngineeringRiskRecord,
        new_likelihood: Optional[int] = None,
        new_impact: Optional[int] = None,
        mitigation_applied: bool = False,
    ) -> EngineeringRiskRecord:
        """
        Recalculates a risk record with reviewer adjustments or mitigation impacts.
        """
        l = new_likelihood if new_likelihood is not None else risk.likelihood
        i = new_impact if new_impact is not None else risk.impact
        score = self.calculate_severity_score(l, i)
        tier = self.get_severity_tier(score)

        # Residual calculation
        if mitigation_applied:
            res_l = max(1, l - 1)
            res_i = max(1, i - 1)
            res_score = self.calculate_severity_score(res_l, res_i)
            res_tier = self.get_severity_tier(res_score)
            status = "MITIGATED"
        else:
            res_tier = risk.residual_severity_tier
            status = risk.review_status

        updated = risk.model_copy(
            update={
                "likelihood": l,
                "impact": i,
                "severity_score": score,
                "severity_tier": tier,
                "residual_severity_tier": res_tier,
                "review_status": status,
            }
        )
        return updated

    def rank_risks_by_priority(
        self, register: EngineeringRiskRegister
    ) -> List[EngineeringRiskRecord]:
        """
        Sorts risks in descending order of severity score (Critical first).
        """
        return sorted(register.risks, key=lambda r: (r.severity_score, r.impact), reverse=True)


_default_risk_scoring_engine: Optional[RiskScoringEngine] = None


def get_risk_scoring_engine() -> RiskScoringEngine:
    """Retrieve singleton RiskScoringEngine."""
    global _default_risk_scoring_engine
    if _default_risk_scoring_engine is None:
        _default_risk_scoring_engine = RiskScoringEngine()
    return _default_risk_scoring_engine

