"""
report_generator.py - Publication-Grade Real Estate Intelligence Report Generator.

Phase 05.8 Intelligence Integration Layer:
Generates structured Markdown and JSON reports for institutional investment committees
with data lineage badges, risk factors, financial tables, and human review signoffs.
"""

from __future__ import annotations
from typing import Dict, Any
from .schemas import DecisionReportResponse


class DecisionReportGenerator:
    """
    Renders auditable markdown decision reports from DecisionReportResponse instances.
    """

    @classmethod
    def to_markdown(cls, report: DecisionReportResponse) -> str:
        """
        Converts DecisionReportResponse into a publication-grade Markdown dossier.
        """
        drivers_md = ""
        for d in report.decision_drivers:
            icon = "[+]" if d.impact == "POSITIVE" else "[-]" if d.impact == "NEGATIVE" else "[~]"
            drivers_md += f"- **{icon} {d.factor}** ({d.weight_importance}): {d.measured_evidence}\n"

        checklist_md = ""
        for i, item in enumerate(report.human_review_checklist, 1):
            checklist_md += f"{i}. [ ] {item}\n"

        warnings_md = ""
        if report.missing_data_warnings:
            warnings_md = "### ⚠️ Missing Data & Integrity Warnings\n"
            for w in report.missing_data_warnings:
                warnings_md += f"- {w}\n"
            warnings_md += "\n"

        qml_section = ""
        if report.qml_assessment:
            q = report.qml_assessment
            qml_section = f"""### ⚛️ Quantum Machine Learning Assessment
- **Model Architecture:** {q.model_version}
- **Simulation Backend:** {q.simulation_backend}
- **Predicted Class:** {q.predicted_label} (Confidence: {q.prediction_probability * 100.0:.1f}%)
- **Classical Baseline:** {q.classical_baseline_prediction} (Confidence: {q.classical_baseline_probability * 100.0:.1f}%)
- **Model Agreement:** {'Aligned' if q.model_agreement else 'Divergent'}
- **Scientific Limitation:** {q.uncertainty_limitation}
"""

        financial_rows = ""
        for s in report.financial.scenarios:
            financial_rows += (
                f"| {s.scenario_name} | ₹{s.acquisition_cost_cr:.2f} Cr | ₹{s.construction_cost_cr:.2f} Cr | "
                f"₹{s.total_project_cost_cr:.2f} Cr | ₹{s.projected_revenue_cr:.2f} Cr | {s.roi_pct:.1f}% | "
                f"{s.break_even_years:.1f} yrs | {'Yes' if s.is_viable else 'No'} |\n"
            )

        suit = report.suitability
        risk = report.risk

        md = f"""# QUANTUM ESTATE X | INVESTMENT DECISION REPORT
**Report Reference:** `{report.report_id}`  
**Execution ID:** `{report.execution_id}`  
**Date Generated:** `{report.timestamp}`  
**Reproducibility Hash:** `{report.reproducibility_hash}`  

---

## 1. EXECUTIVE SUMMARY
- **Asset Identifier:** {report.parcel_id} ({report.parcel_name})
- **Geographic Coordinates:** {report.location_coordinates.get('latitude', 0.0):.6f}° N, {report.location_coordinates.get('longitude', 0.0):.6f}° E
- **Strategic Recommendation:** **{report.recommendation}**
- **Rationale:** {report.recommendation_rationale}

{warnings_md}
---

## 2. SPATIAL SUITABILITY & INFRASTRUCTURE RATING
- **Composite Suitability Score:** **{suit.composite_suitability_score:.1f} / 100.0 (Grade {suit.grade})**
- **Data Completeness:** {suit.data_completeness_pct:.1f}%
- **Confidence Score:** {suit.confidence_score:.1f}%
- **Scientific Summary:** {suit.scientific_summary}

---

## 3. MULTI-DIMENSIONAL RISK PROFILE
- **Composite Risk Rating:** **{risk.composite_risk_score:.1f} / 100.0 ({risk.overall_risk_level})**
- **Floodline Hazard:** {'DETECTED (River Buffer Intersection)' if risk.flood_hazard_detected else 'None Detected'}
- **Hill Slope Hazard:** {'DETECTED (>15° incline)' if risk.hill_slope_hazard_detected else 'None Detected'}
- **Defence Proximity Clearance:** {'VIOLATION (Restricted Zone)' if risk.defence_buffer_violation else 'Clear'}
- **Regulatory Friction Index:** {risk.regulatory_friction_index:.1f} / 100.0
- **Scientific Summary:** {risk.scientific_summary}

---

## 4. FINANCIAL FEASIBILITY SCENARIOS
| Scenario | Land Cost | Const Cost | Total Cost | GDV Revenue | ROI (%) | Break-Even | Viable |
|:---------|:----------|:-----------|:-----------|:------------|:--------|:-----------|:-------|
{financial_rows}
- **Baseline Hurdle ROI:** {report.financial.baseline_roi_pct:.1f}%
- **Downside Stress Test (Price -20%, Cost +20%):** {report.financial.sensitivity_analysis.get('downside_stress_test_roi_pct', 'N/A')}%

---

## 5. HYBRID QUANTUM INTELLIGENCE
{qml_section}

---

## 6. DECISION DRIVERS
{drivers_md}

---

## 7. MANDATORY HUMAN-IN-THE-LOOP DUE DILIGENCE CHECKLIST
> **Statutory Notice:** Automated models do not certify title or regulatory clearances. The following checks are mandatory before binding financial commitments:

{checklist_md}

---
*Disclaimer: {report.disclaimer}*
"""
        return md

