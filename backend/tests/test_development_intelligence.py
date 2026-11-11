"""
Phase 07.1 — Development & Engineering Intelligence Engine Tests.
Validates statutory regulatory lookups, UDCPR 2020 Table 6-A FSI equations,
marginal setback derivations, zoning classification, land use permissibility,
missing data handling, and cryptographic provenance tracking.
"""

from __future__ import annotations

import pytest

from backend.app.engines.development_intelligence import (
    DEFAULT_CONSERVATIVE_ROAD_WIDTH_M,
    MANDATORY_RG_OPEN_SPACE_PCT,
    BuildingTypologyEnum,
    DevelopmentProvenanceTracker,
    DevelopmentRegulatoryEngine,
    FSIEntitlementBreakdown,
    GroundCoverageNorms,
    LandUsePermissibilityEngine,
    LandUseZone,
    PermissibilityStatus,
    PlanningAuthority,
    RegulatoryConfidence,
    SetbackRequirements,
    StatutoryDevelopmentRegistry,
    ZoningAssessmentResponse,
    ZoningIntelligenceEngine,
    get_development_registry,
    get_front_setback_meters,
    get_regulatory_engine,
    get_side_rear_setback_meters,
)


# ═══════════════════════════════════════════════════════════════════════
# 1. STATUTORY REGISTRY FSI & SETBACK TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_statutory_development_registry_fsi_lookups():
    """Verify UDCPR Table 6-A FSI lookups across road width tiers for municipal areas."""
    registry = get_development_registry()

    # Case 1: Road < 9m -> Base 1.10, Premium 0.0, TDR 0.0, Max 1.10
    res_narrow = registry.lookup_fsi_entitlements(
        authority=PlanningAuthority.PMC,
        road_width_m=7.5,
        zone=LandUseZone.R2_RESIDENTIAL,
    )
    assert res_narrow.base_fsi == 1.10
    assert res_narrow.premium_fsi_max == 0.0
    assert res_narrow.tdr_max == 0.0
    assert res_narrow.total_maximum_potential_fsi == 1.10

    # Case 2: Road 9m - 12m -> Base 1.10, Premium 0.30, TDR 0.40, Max 1.80
    res_sub_art = registry.lookup_fsi_entitlements(
        authority=PlanningAuthority.PMC,
        road_width_m=10.0,
        zone=LandUseZone.R2_RESIDENTIAL,
    )
    assert res_sub_art.base_fsi == 1.10
    assert res_sub_art.premium_fsi_max == 0.30
    assert res_sub_art.tdr_max == 0.40
    assert res_sub_art.total_maximum_potential_fsi == 1.80

    # Case 3: Road 18m - 24m -> Base 1.20, Premium 0.50, TDR 0.90, Max 2.60
    res_arterial = registry.lookup_fsi_entitlements(
        authority=PlanningAuthority.PMC,
        road_width_m=20.0,
        zone=LandUseZone.COMMERCIAL_C2,
    )
    assert res_arterial.base_fsi == 1.20
    assert res_arterial.premium_fsi_max == 0.50
    assert res_arterial.tdr_max == 0.90
    assert res_arterial.total_maximum_potential_fsi == 2.60

    # Case 4: Road >= 30m -> Base 1.40, Premium 0.50, TDR 1.40, Max 3.30
    res_express = registry.lookup_fsi_entitlements(
        authority=PlanningAuthority.PMC,
        road_width_m=36.0,
        zone=LandUseZone.COMMERCIAL_C2,
    )
    assert res_express.base_fsi == 1.40
    assert res_express.premium_fsi_max == 0.50
    assert res_express.tdr_max == 1.40
    assert res_express.total_maximum_potential_fsi == 3.30


def test_pmrda_regional_fsi_calibration():
    """Verify that PMRDA regional authority outside municipal limits applies regional Table 6-A scaling."""
    registry = get_development_registry()

    res_pmrda = registry.lookup_fsi_entitlements(
        authority=PlanningAuthority.PMRDA,
        road_width_m=10.0,
        zone=LandUseZone.R2_RESIDENTIAL,
    )
    # PMRDA regional allows Base 1.00, Premium 0.20, TDR 0.20 -> Max 1.40 on 9-12m road
    assert res_pmrda.base_fsi == 1.00
    assert res_pmrda.total_maximum_potential_fsi == 1.40
    assert "Regional Authority (PMRDA)" in res_pmrda.applicable_regulation


def test_it_park_incentive_fsi():
    """Verify that IT/ITES SEZ projects on roads >= 18m unlock up to 3.0-4.0 FSI under UDCPR Clause 10.3."""
    registry = get_development_registry()

    res_it = registry.lookup_fsi_entitlements(
        authority=PlanningAuthority.PMC,
        road_width_m=24.0,
        zone=LandUseZone.COMMERCIAL_C2,
        is_it_park=True,
    )
    # 2.90 + 0.70 incentive = 3.60 potential FSI
    assert res_it.total_maximum_potential_fsi >= 3.50
    assert "IT Park Incentive" in res_it.applicable_regulation


def test_bdp_and_agricultural_zero_or_restricted_fsi():
    """Verify strict non-development guard for BDP hillslopes and agricultural green zones."""
    registry = get_development_registry()

    # BDP Hill slope
    res_bdp = registry.lookup_fsi_entitlements(
        authority=PlanningAuthority.PMC,
        road_width_m=20.0,
        zone=LandUseZone.BDP_HILL_SLOPE,
    )
    assert res_bdp.base_fsi == 0.0
    assert res_bdp.total_maximum_potential_fsi == 0.0
    assert "PROHIBITED" in res_bdp.disclaimer

    # Agricultural zone
    res_agri = registry.lookup_fsi_entitlements(
        authority=PlanningAuthority.PMRDA,
        road_width_m=12.0,
        zone=LandUseZone.AGRICULTURAL_NO_DEV,
    )
    assert res_agri.base_fsi == 0.05
    assert res_agri.total_maximum_potential_fsi == 0.05


def test_statutory_setbacks_and_coverage_derivation():
    """Verify front setbacks under Table 6-B and side/rear margins based on building height."""
    registry = get_development_registry()

    # Front setbacks
    assert get_front_setback_meters(8.0) == 3.0
    assert get_front_setback_meters(15.0) == 4.5
    assert get_front_setback_meters(20.0) == 6.0
    assert get_front_setback_meters(28.0) == 9.0
    assert get_front_setback_meters(36.0) == 12.0

    # Side and rear margins
    assert get_side_rear_setback_meters(12.0) == 3.0
    assert get_side_rear_setback_meters(18.0) == 4.5
    assert get_side_rear_setback_meters(30.0) == 6.0
    assert get_side_rear_setback_meters(50.0) == 10.0  # max(9.0, 50/5)

    # Ground coverage & RG open space
    cov_small = registry.lookup_coverage_norms(LandUseZone.R2_RESIDENTIAL, plot_area_sqm=2000.0)
    assert cov_small.max_permissible_coverage_pct == 45.0
    assert cov_small.mandatory_rg_pct == 0.0  # < 4000 sqm (0.4 ha)

    cov_large = registry.lookup_coverage_norms(LandUseZone.R2_RESIDENTIAL, plot_area_sqm=8000.0)
    assert cov_large.max_permissible_coverage_pct == 40.0
    assert cov_large.mandatory_rg_pct == 10.0  # >= 4000 sqm requires 10% RG


# ═══════════════════════════════════════════════════════════════════════
# 2. LAND USE PERMISSIBILITY TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_land_use_permissibility_matrix():
    """Verify permitted vs prohibited activity classification across statutory zones."""
    engine = LandUsePermissibilityEngine()

    # In R1 (pure residential on narrow road 8m)
    r1_matrix = {
        r.typology: r
        for r in engine.evaluate_permissibility(LandUseZone.R1_RESIDENTIAL, road_width_m=8.0, plot_area_sqm=3000.0)
    }
    assert r1_matrix[BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE].status == PermissibilityStatus.PERMITTED
    assert r1_matrix[BuildingTypologyEnum.COMMERCIAL_OFFICE].status == PermissibilityStatus.PROHIBITED
    assert r1_matrix[BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING].status == PermissibilityStatus.PROHIBITED

    # In Industrial I2
    i2_matrix = {
        r.typology: r
        for r in engine.evaluate_permissibility(LandUseZone.INDUSTRIAL_I2, road_width_m=18.0, plot_area_sqm=10000.0)
    }
    assert i2_matrix[BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING].status == PermissibilityStatus.PERMITTED
    assert i2_matrix[BuildingTypologyEnum.WAREHOUSE_LOGISTICS].status == PermissibilityStatus.PERMITTED
    assert i2_matrix[BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE].status == PermissibilityStatus.PROHIBITED

    # In BDP Hill slope
    bdp_matrix = {
        r.typology: r
        for r in engine.evaluate_permissibility(LandUseZone.BDP_HILL_SLOPE, road_width_m=12.0, plot_area_sqm=5000.0)
    }
    for item in bdp_matrix.values():
        assert item.status == PermissibilityStatus.PROHIBITED


def test_environmental_clearance_flagging():
    """Verify that BUA >= 20,000 m² automatically flags Environment Clearance (EC) requirement."""
    engine = LandUsePermissibilityEngine()

    res = engine.evaluate_permissibility(
        zone=LandUseZone.COMMERCIAL_C2,
        road_width_m=24.0,
        plot_area_sqm=12000.0,
        proposed_built_up_sqm=25000.0,
    )
    comm_item = next(r for r in res if r.typology == BuildingTypologyEnum.COMMERCIAL_OFFICE)
    assert comm_item.requires_environmental_clearance is True
    assert any("EIA Notification 2006" in cond for cond in comm_item.conditions)


# ═══════════════════════════════════════════════════════════════════════
# 3. ZONING & AUTHORITY DETERMINATION TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_zoning_intelligence_engine_known_envelopes():
    """Verify spatial identification of statutory planning zones and municipal authorities."""
    engine = ZoningIntelligenceEngine()

    # 1. Chakan MIDC Industrial Area
    chakan = engine.identify_zoning("PUN-CHK-01", lat=18.7562, lng=73.8540)
    assert chakan.planning_authority == PlanningAuthority.MIDC
    assert chakan.identified_zone == LandUseZone.INDUSTRIAL_I2
    assert chakan.confidence_state == RegulatoryConfidence.VERIFIED_OFFICIAL

    # 2. Hinjawadi IT SEZ
    hinj = engine.identify_zoning("PUN-HNW-01", lat=18.5912, lng=73.7198)
    assert hinj.planning_authority == PlanningAuthority.MIDC
    assert hinj.identified_zone == LandUseZone.COMMERCIAL_C2
    assert "Hinjawadi" in chakan.provenance_hash or hinj.identified_zone == LandUseZone.COMMERCIAL_C2

    # 3. Taljai BDP Hills
    taljai = engine.identify_zoning("PUN-TLJ-01", lat=18.4750, lng=73.8400)
    assert taljai.planning_authority == PlanningAuthority.PMC
    assert taljai.identified_zone == LandUseZone.BDP_HILL_SLOPE

    # 4. NDA Defence Buffer
    nda = engine.identify_zoning("PUN-NDA-01", lat=18.4700, lng=73.7600)
    assert nda.planning_authority == PlanningAuthority.CANTONMENT
    assert nda.identified_zone == LandUseZone.DEFENCE_SPECIAL


# ═══════════════════════════════════════════════════════════════════════
# 4. REGULATORY ENGINE INTEGRATION & PROVENANCE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_regulatory_engine_complete_profile():
    """Verify master regulatory engine synthesizes FSI, setbacks, coverage, and height limits."""
    reg_engine = get_regulatory_engine()

    profile = reg_engine.generate_regulatory_profile(
        parcel_id="PUN-WKD-01",
        parcel_name="Wakad High Street Corridor",
        lat=18.5987,
        lng=73.7651,
        road_width_m=18.0,
        plot_area_sqm=5000.0,
        proposed_height_m=24.0,
    )
    assert profile.parcel_id == "PUN-WKD-01"
    assert profile.fsi_entitlements.governing_road_width_m == 18.0
    assert profile.fsi_entitlements.base_fsi >= 1.10
    assert profile.fsi_entitlements.total_maximum_potential_fsi >= 2.40
    assert profile.setbacks.front_setback_m == 6.0
    assert profile.setbacks.rear_setback_m == 4.5
    assert profile.coverage_norms.mandatory_rg_pct == 10.0
    assert profile.provenance_hash.startswith("sha256:")


def test_regulatory_engine_missing_road_width_recovery():
    """Verify engine handles missing/unspecified road width with conservative default and warning."""
    reg_engine = get_regulatory_engine()

    profile = reg_engine.generate_regulatory_profile(
        parcel_id="PUN-UNV-01",
        parcel_name="Unsurveyed Agricultural Parcel",
        lat=18.5200,
        lng=73.8500,
        road_width_m=None,  # Missing
        plot_area_sqm=4000.0,
    )
    # Must use conservative fallback
    assert profile.fsi_entitlements.governing_road_width_m == DEFAULT_CONSERVATIVE_ROAD_WIDTH_M
    assert profile.confidence_state == RegulatoryConfidence.ESTIMATED_STATUTORY_RULE
    assert any("Abutting road width is unverified" in disc for disc in profile.statutory_disclaimers)


def test_provenance_tracker_audit_and_hashing():
    """Verify input completeness audit and SHA-256 cryptographic hashing."""
    audit = DevelopmentProvenanceTracker.audit_input_completeness(
        road_width_m=None,
        plot_area_sqm=5000.0,
        soil_sbc_kn_m2=None,
        has_geotechnical_survey=False,
        has_sanctioned_demarcation=False,
    )
    assert audit["completeness_percentage"] < 100.0
    assert len(audit["missing_deficiencies"]) >= 2
    assert any("geotechnical borehole" in d for d in audit["missing_deficiencies"])

    hash_val = DevelopmentProvenanceTracker.compute_hash({"test_key": "test_val", "number": 42})
    assert hash_val.startswith("sha256:")
    assert len(hash_val) == 71  # "sha256:" + 64 hex characters

