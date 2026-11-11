"""
QUANTUM ESTATE X — DEVELOPMENT INTELLIGENCE ENGINE (PHASE 07.6)
Feasibility Evidence & Data Completeness Engine
Quantifies transparency, input verification status, and missing critical engineering data.
"""

from typing import Dict, Any, List, Optional
from .schemas import DataCompletenessReport


class FeasibilityEvidenceEngine:
    """
    Evaluates evidence quality, data provenance completeness, and investigative gaps.
    """

    def calculate_completeness(
        self,
        has_geotechnical_borehole: bool = False,
        has_verified_survey: bool = True,
        has_infra_connectivity_data: bool = True,
        has_cost_estimate: bool = True,
        has_schedule_plan: bool = True,
        has_financial_model: bool = True
    ) -> DataCompletenessReport:
        """
        Computes the Data Completeness Index across standard project evaluation attributes.
        """
        # Standard 20 critical engineering & development attributes evaluated
        total_fields = 20

        # Tiers of evidence
        verified_official = 8 if not has_geotechnical_borehole else 9
        verified_open = 3      # OSM road network, satellite footprint alignment, topography DEM
        user_provided = 2      # Selected typology, initial parcel boundary selection
        estimated = 4          # DSR 2026 construction rates, CPM task durations, occupancy density, RWH filter loss
        synthetic = 1          # Monte Carlo schedule variance distribution
        missing_unverified = 2 if not has_geotechnical_borehole else 1

        if not has_infra_connectivity_data:
            missing_unverified += 1
            verified_official -= 1

        # Weighted completeness index
        # Official: 1.0, Open: 0.85, User: 0.70, Estimated: 0.50, Synthetic: 0.25, Missing: 0.0
        score_sum = (
            (verified_official * 1.0) +
            (verified_open * 0.85) +
            (user_provided * 0.70) +
            (estimated * 0.50) +
            (synthetic * 0.25)
        )
        completeness_pct = round((score_sum / total_fields) * 100.0, 1)

        critical_missing: List[str] = []
        quality_warnings: List[str] = []
        required_investigations: List[str] = []

        if not has_geotechnical_borehole:
            critical_missing.append("Geotechnical soil borehole investigation report (Safe Bearing Capacity unverified).")
            quality_warnings.append("Foundation cost and depth estimated using regional hard basalt baseline assumption (250 kN/m²).")
            required_investigations.append("Subsoil borehole testing (minimum 3 boreholes to 10m depth or bedrock).")

        if not has_verified_survey:
            critical_missing.append("Total Station physical boundary survey.")
            quality_warnings.append("Parcel geometry derived from cadastral vector GIS layer.")
            required_investigations.append("Boundary demarcation and CTS survey verification.")

        critical_missing.append("MSEDCL transformer load sanction letter (Power availability indicative).")
        required_investigations.append("Formal utility load sanction application to MSEDCL.")

        return DataCompletenessReport(
            completeness_index_pct=completeness_pct,
            total_fields_evaluated=total_fields,
            verified_official_count=verified_official,
            verified_open_data_count=verified_open,
            user_provided_count=user_provided,
            estimated_count=estimated,
            synthetic_count=synthetic,
            missing_unverified_count=missing_unverified,
            critical_missing_fields=critical_missing,
            quality_warnings=quality_warnings,
            required_investigations=required_investigations
        )


_feasibility_evidence_engine_instance: Optional[FeasibilityEvidenceEngine] = None

def get_feasibility_evidence_engine() -> FeasibilityEvidenceEngine:
    global _feasibility_evidence_engine_instance
    if _feasibility_evidence_engine_instance is None:
        _feasibility_evidence_engine_instance = FeasibilityEvidenceEngine()
    return _feasibility_evidence_engine_instance
