"""
decision_engine.py - Transparent Decision Synthesis & Human Review Engine.

Phase 05.8 Intelligence Integration Layer:
Synthesizes multi-criteria suitability, 5-dimensional risk, multi-scenario financials,
and QML predictions into an auditable investment recommendation with human review checklists.
"""

from __future__ import annotations
import hashlib
import json
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Union

from .config import DecisionRecommendationType
from .schemas import (
    NormalizedParcelData,
    SuitabilityEvaluationResponse,
    RiskEvaluationResponse,
    FinancialScenarioResponse,
    QMLPredictionResult,
    DecisionExplanationFactor,
    DecisionReportResponse,
)


class DecisionIntelligenceEngine:
    """
    Synthesizes findings across all intelligence pipelines to produce transparent,
    explainable investment decisions with mandatory human-in-the-loop audit gates.
    """

    @classmethod
    def synthesize_decision(
        cls,
        parcel: NormalizedParcelData,
        suitability: SuitabilityEvaluationResponse,
        risk: RiskEvaluationResponse,
        financial: FinancialScenarioResponse,
        qml_assessment: Optional[QMLPredictionResult] = None,
        execution_id: Optional[str] = None,
    ) -> DecisionReportResponse:
        """
        Combines analytical dimensions into an auditable decision report.
        """
        exec_id = execution_id or f"exec_dec_{hashlib.md5(parcel.parcel_id.encode()).hexdigest()[:8]}"
        report_id = f"REP-{parcel.parcel_id}-{int(time.time())}"
        now_iso = datetime.now(timezone.utc).isoformat()

        # ── 1. Decision Drivers Extraction ──
        drivers: List[DecisionExplanationFactor] = []

        # Suitability Driver
        if suitability.composite_suitability_score >= 75.0:
            drivers.append(
                DecisionExplanationFactor(
                    factor="Spatial Suitability Index",
                    impact="POSITIVE",
                    weight_importance="HIGH",
                    measured_evidence=f"Grade {suitability.grade} with composite score {suitability.composite_suitability_score:.1f}/100.",
                )
            )
        else:
            drivers.append(
                DecisionExplanationFactor(
                    factor="Spatial Suitability Index",
                    impact="NEGATIVE",
                    weight_importance="HIGH",
                    measured_evidence=f"Sub-optimal score {suitability.composite_suitability_score:.1f}/100 (Grade {suitability.grade}).",
                )
            )

        # Risk Driver
        if risk.composite_risk_score <= 35.0:
            drivers.append(
                DecisionExplanationFactor(
                    factor="Composite Risk Rating",
                    impact="POSITIVE",
                    weight_importance="CRITICAL",
                    measured_evidence=f"Overall risk level {risk.overall_risk_level} ({risk.composite_risk_score:.1f}/100).",
                )
            )
        else:
            drivers.append(
                DecisionExplanationFactor(
                    factor="Composite Risk Rating",
                    impact="NEGATIVE",
                    weight_importance="CRITICAL",
                    measured_evidence=f"Elevated risk score {risk.composite_risk_score:.1f}/100 ({risk.overall_risk_level}).",
                )
            )

        # Environmental Violations
        if risk.flood_hazard_detected:
            drivers.append(
                DecisionExplanationFactor(
                    factor="Flood Hazard Zone",
                    impact="NEGATIVE",
                    weight_importance="CRITICAL",
                    measured_evidence="Parcel intersects designated river blue/red flood buffer.",
                )
            )

        if risk.defence_buffer_violation:
            drivers.append(
                DecisionExplanationFactor(
                    factor="Defence Security Zone",
                    impact="NEGATIVE",
                    weight_importance="CRITICAL",
                    measured_evidence="Parcel is within restricted defense establishment clearance radius.",
                )
            )

        # Financial ROI Driver
        if financial.baseline_roi_pct >= 18.0:
            drivers.append(
                DecisionExplanationFactor(
                    factor="Financial Return Hurdle",
                    impact="POSITIVE",
                    weight_importance="HIGH",
                    measured_evidence=f"Baseline ROI {financial.baseline_roi_pct:.1f}% exceeds institutional benchmark (15.0%).",
                )
            )
        elif financial.baseline_roi_pct >= 12.0:
            drivers.append(
                DecisionExplanationFactor(
                    factor="Financial Return Hurdle",
                    impact="NEUTRAL",
                    weight_importance="MODERATE",
                    measured_evidence=f"Baseline ROI {financial.baseline_roi_pct:.1f}% meets minimum hurdle (12.0%).",
                )
            )
        else:
            drivers.append(
                DecisionExplanationFactor(
                    factor="Financial Return Hurdle",
                    impact="NEGATIVE",
                    weight_importance="HIGH",
                    measured_evidence=f"Sub-hurdle ROI {financial.baseline_roi_pct:.1f}% under baseline conditions.",
                )
            )

        # QML Assessment Driver (if present)
        if qml_assessment:
            drivers.append(
                DecisionExplanationFactor(
                    factor=f"Quantum ML Assessment ({qml_assessment.model_type.upper()})",
                    impact="POSITIVE" if qml_assessment.predicted_class == 1 else "NEGATIVE",
                    weight_importance="MODERATE",
                    measured_evidence=f"Predicted '{qml_assessment.predicted_label}' with {qml_assessment.prediction_probability*100.0:.1f}% confidence. Agreement with classical baseline: {qml_assessment.model_agreement}.",
                )
            )

        # ── 2. Missing Data Warnings ──
        warnings: List[str] = []
        if parcel.data_completeness_pct < 80.0:
            warnings.append(
                f"Data completeness is {parcel.data_completeness_pct:.1f}%. Certain municipal utility scores are unverified."
            )
        if parcel.is_synthetic_fixture:
            warnings.append(
                "SYNTHETIC BENCHMARK FIXTURE: This parcel uses simulated parameters; not a statutory cadastral title."
            )

        # ── 3. Investment Recommendation Classification ──
        suit_score = suitability.composite_suitability_score
        risk_score = risk.composite_risk_score
        roi_pct = financial.baseline_roi_pct
        has_fatal_flaw = risk.flood_hazard_detected or risk.defence_buffer_violation or roi_pct < 5.0

        if has_fatal_flaw or risk_score >= 70.0:
            rec = DecisionRecommendationType.DEFER_REJECT.value
            rationale = "Critical constraints detected: environmental flood zone, defense restriction, or sub-hurdle economics prevent immediate capital deployment."
        elif suit_score >= 75.0 and risk_score <= 40.0 and roi_pct >= 15.0:
            rec = DecisionRecommendationType.STRONG_ACQUISITION.value
            rationale = "Exceptional institutional profile: top-tier spatial suitability, manageable risk, and robust financial margins above benchmark hurdles."
        elif suit_score >= 60.0 and risk_score <= 60.0 and roi_pct >= 12.0:
            rec = DecisionRecommendationType.QUALIFIED_ACQUISITION.value
            rationale = "Commercially viable acquisition subject to targeted infrastructure and regulatory condition precedents."
        else:
            rec = DecisionRecommendationType.FURTHER_DUE_DILIGENCE.value
            rationale = "Marginal indicators or unverified data points require on-site technical and legal due diligence before investment committee signoff."

        # ── 4. Human Review Checklist ──
        human_review_required = True  # Always mandate human signoff for fiduciary real estate commitments
        checklist = [
            "Verify official 7/12 extract, 8A land revenue records, and mutation entries at local Talathi/Tahsil office.",
            "Confirm statutory zoning classification against PMRDA / PMC Draft Development Plan 2041.",
            "Verify site boundary coordinates against official City Survey / DLR demarcated map.",
            "Conduct environmental site assessment for natural drainage streams, nallas, and groundwater table.",
            "Verify MSEDCL power substation evacuation capacity and MIDC/PMRDA water supply sanction.",
            "Confirm physical road access right-of-way and absence of disputed access easements.",
        ]

        # ── 5. Reproducibility Hash ──
        hash_payload = {
            "parcel_id": parcel.parcel_id,
            "suit_score": suit_score,
            "risk_score": risk_score,
            "roi_pct": roi_pct,
            "recommendation": rec,
            "timestamp": now_iso,
        }
        rep_hash = hashlib.sha256(json.dumps(hash_payload, sort_keys=True).encode()).hexdigest()

        return DecisionReportResponse(
            report_id=report_id,
            execution_id=exec_id,
            timestamp=now_iso,
            parcel_id=parcel.parcel_id,
            parcel_name=parcel.name,
            location_coordinates={"latitude": parcel.latitude, "longitude": parcel.longitude},
            recommendation=rec,
            recommendation_rationale=rationale,
            suitability=suitability,
            risk=risk,
            financial=financial,
            qml_assessment=qml_assessment,
            decision_drivers=drivers,
            missing_data_warnings=warnings,
            human_review_required=human_review_required,
            human_review_checklist=checklist,
            reproducibility_hash=rep_hash,
            disclaimer="This automated evaluation is an analytical decision-support tool. It does not constitute legal title certification, environmental clearance, or fiduciary investment endorsement.",
        )
