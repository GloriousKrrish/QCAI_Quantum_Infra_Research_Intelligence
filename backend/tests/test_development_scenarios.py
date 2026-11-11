"""
Phase 07.3 — Development Scenario Generation & Conceptual 3D Massing Tests.
Validates building typology profiles, UTM Zone 43N massing geometry generation,
multi-scenario synthesis, statutory validation checks, multi-criteria trade-off comparison,
SQLite WAL persistence, and FastAPI REST endpoints.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.app.engines.development_intelligence import (
    BuildingBlockMassing,
    BuildingTypologyEnum,
    Conceptual3DMassingEngine,
    DevelopmentScenario,
    DevelopmentScenarioComparator,
    DevelopmentScenarioGenerator,
    DevelopmentScenarioRepository,
    DevelopmentScenarioValidator,
    LandUseZone,
    MassingBlockType,
    PlanningAuthority,
    RegulatoryProfileResponse,
    ScenarioValidationStatus,
    TypologyParameters,
    get_development_registry,
    get_massing_engine,
    get_regulatory_engine,
    get_scenario_comparator,
    get_scenario_generator,
    get_scenario_repository,
    get_scenario_validator,
    get_typology_registry,
)
from backend.main import app

client = TestClient(app)


# ═══════════════════════════════════════════════════════════════════════
# 1. TYPOLOGY REGISTRY TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_all_nine_typologies_registered():
    """Verify all 9 building typologies exist with physical and statutory specifications."""
    registry = get_typology_registry()
    typologies = registry.list_all_typologies()
    assert len(typologies) == 9

    typ_enums = {t.typology for t in typologies}
    expected_enums = {
        BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE,
        BuildingTypologyEnum.RESIDENTIAL_STANDARD,
        BuildingTypologyEnum.RESIDENTIAL_PREMIUM,
        BuildingTypologyEnum.COMMERCIAL_OFFICE,
        BuildingTypologyEnum.RETAIL_COMMERCIAL,
        BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING,
        BuildingTypologyEnum.WAREHOUSE_LOGISTICS,
        BuildingTypologyEnum.MIXED_USE_INTEGRATED,
        BuildingTypologyEnum.INSTITUTIONAL,
    }
    assert typ_enums == expected_enums

    # Check key engineering parameters for specific typologies
    std_res = registry.get_typology(BuildingTypologyEnum.RESIDENTIAL_STANDARD)
    assert std_res.floor_to_floor_height_m == 3.10
    assert std_res.efficiency_ratio == 0.78
    assert std_res.indicative_cost_per_sqft > 0

    logistics = registry.get_typology(BuildingTypologyEnum.WAREHOUSE_LOGISTICS)
    assert logistics.floor_to_floor_height_m >= 10.0
    assert logistics.max_typical_floors == 1


def test_zone_permissible_typologies():
    """Verify zoning permissibility mapping across statutory zones."""
    registry = get_typology_registry()

    # R1 purely allows residential and institutional
    r1_typs = registry.get_permissible_typologies_for_zone(LandUseZone.R1_RESIDENTIAL)
    assert BuildingTypologyEnum.RESIDENTIAL_STANDARD in r1_typs
    assert BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING not in r1_typs

    # Industrial zone allows industrial manufacturing & warehouse logistics
    i2_typs = registry.get_permissible_typologies_for_zone(LandUseZone.INDUSTRIAL_I2)
    assert BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING in i2_typs
    assert BuildingTypologyEnum.WAREHOUSE_LOGISTICS in i2_typs
    assert BuildingTypologyEnum.RESIDENTIAL_PREMIUM not in i2_typs


# ═══════════════════════════════════════════════════════════════════════
# 2. 3D MASSING ENGINE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_massing_engine_utm_wgs84_geojson():
    """Verify 3D massing geometry generation with UTM 43N projections and MapLibre attributes."""
    engine = get_massing_engine()
    reg_engine = get_regulatory_engine()

    lat, lng = 18.5204, 73.8567  # Pune city center
    plot_sqm = 10000.0  # 1 hectare
    reg_profile = reg_engine.generate_regulatory_profile(
        parcel_id="test_parcel_01",
        parcel_name="Shivajinagar Test Plot",
        lat=lat,
        lng=lng,
        road_width_m=18.0,
        plot_area_sqm=plot_sqm,
    )

    blocks_input = [
        {
            "block_id": "test_t1",
            "block_name": "Tower A",
            "block_type": MassingBlockType.TOWER,
            "floor_count": 20,
            "floor_to_floor_height_m": 3.10,
            "footprint_sqm": 800.0,
            "aspect_ratio": 1.25,
            "typology": BuildingTypologyEnum.RESIDENTIAL_STANDARD,
            "color_hex": "#2563EB",
            "efficiency_pct": 78.0,
        },
        {
            "block_id": "test_t2",
            "block_name": "Tower B",
            "block_type": MassingBlockType.TOWER,
            "floor_count": 18,
            "floor_to_floor_height_m": 3.10,
            "footprint_sqm": 750.0,
            "aspect_ratio": 1.25,
            "typology": BuildingTypologyEnum.RESIDENTIAL_STANDARD,
            "color_hex": "#2563EB",
            "efficiency_pct": 78.0,
        },
    ]

    blocks, geojson_resp = engine.generate_massing(
        parcel_id="test_parcel_01",
        scenario_id="test_scen_01",
        center_lat=lat,
        center_lng=lng,
        gross_plot_area_sqm=plot_sqm,
        net_plot_area_sqm=plot_sqm * 0.95,
        setbacks=reg_profile.setbacks,
        blocks_data=blocks_input,
    )

    assert len(blocks) == 2
    assert blocks[0].total_height_m == round(20 * 3.10, 2)
    assert blocks[1].total_height_m == round(18 * 3.10, 2)
    assert len(blocks[0].polygon_coordinates_wgs84) >= 4

    # Validate MapLibre GeoJSON
    fc = geojson_resp.feature_collection
    assert fc["type"] == "FeatureCollection"
    assert len(fc["features"]) == 2

    f1 = fc["features"][0]
    assert f1["properties"]["fill-extrusion-height"] == blocks[0].total_height_m
    assert f1["properties"]["fill-extrusion-color"] == "#2563EB"
    assert f1["geometry"]["type"] == "Polygon"

    # Setback and RG GeoJSON features
    assert geojson_resp.setback_boundary_geojson is not None
    assert geojson_resp.open_space_geojson is not None


# ═══════════════════════════════════════════════════════════════════════
# 3. SCENARIO GENERATOR & VALIDATOR TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_scenario_generator_synthesis():
    """Verify scenario generation from parcel attributes with statutory entitlements."""
    generator = get_scenario_generator()

    scenario, massing_geo = generator.generate_scenario_for_typology(
        parcel_id="pune_hinjawadi_it_01",
        parcel_name="Hinjawadi Phase 1 Parcel",
        center_lat=18.5913,
        center_lng=73.7389,
        area_acres=3.0,
        road_width_m=24.0,
        zone=LandUseZone.COMMERCIAL_C2,
        authority=PlanningAuthority.PCMC,
        typology=BuildingTypologyEnum.COMMERCIAL_OFFICE,
    )

    assert scenario.parcel_id == "pune_hinjawadi_it_01"
    assert scenario.typology == BuildingTypologyEnum.COMMERCIAL_OFFICE
    assert scenario.total_bua_sqft > 0
    assert scenario.achieved_fsi > 0
    assert scenario.ground_coverage_pct <= 50.0
    assert len(scenario.blocks) >= 1
    assert scenario.estimated_cost_crore > 0
    assert scenario.estimated_duration_months >= 12
    assert scenario.validation_status in (
        ScenarioValidationStatus.WITHIN_VERIFIED_LIMITS,
        ScenarioValidationStatus.WITHIN_INDICATIVE_LIMITS,
    )


def test_scenario_validator_detects_violations():
    """Verify that the validator flags FSI, height, and coverage violations correctly."""
    generator = get_scenario_generator()
    validator = get_scenario_validator()
    reg_engine = get_regulatory_engine()

    lat, lng = 18.5204, 73.8567
    area_acres = 1.0
    plot_sqm = area_acres * 4046.8564

    # 1. Generate valid scenario
    scenario, _ = generator.generate_scenario_for_typology(
        parcel_id="val_test_01",
        parcel_name="Kharadi Small Plot",
        center_lat=lat,
        center_lng=lng,
        area_acres=area_acres,
        road_width_m=12.0,
        zone=LandUseZone.R2_RESIDENTIAL,
        authority=PlanningAuthority.PMC,
        typology=BuildingTypologyEnum.RESIDENTIAL_STANDARD,
    )

    reg_profile = reg_engine.generate_regulatory_profile(
        parcel_id="val_test_01",
        parcel_name="Kharadi Small Plot",
        lat=lat,
        lng=lng,
        road_width_m=12.0,
        plot_area_sqm=plot_sqm,
    )

    valid_res = validator.validate_scenario(scenario, reg_profile)
    assert valid_res.is_compliant is True

    # 2. Artificially inflate FSI to simulate violation
    scenario.achieved_fsi = 5.50  # Far exceeds UDCPR Table 6-A limit of 2.25
    scenario.total_bua_sqm = scenario.net_plot_area_sqm * 5.50

    fsi_viol_res = validator.validate_scenario(scenario, reg_profile)
    assert fsi_viol_res.is_compliant is False
    assert fsi_viol_res.status == ScenarioValidationStatus.EXCEEDS_DEVELOPMENT_CAPACITY
    assert any("exceeds statutory maximum" in v.lower() for v in fsi_viol_res.violations)

    # 3. Simulate excessive ground coverage
    scenario.achieved_fsi = 1.50
    scenario.ground_coverage_pct = 75.0  # Max is 45-50%
    cov_viol_res = validator.validate_scenario(scenario, reg_profile)
    assert cov_viol_res.is_compliant is False
    assert any("ground coverage" in v.lower() for v in cov_viol_res.violations)


# ═══════════════════════════════════════════════════════════════════════
# 4. SCENARIO COMPARATOR & TRADE-OFF TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_scenario_comparator_multi_criteria():
    """Verify multi-criteria comparison across multiple generated scenarios."""
    generator = get_scenario_generator()
    comparator = get_scenario_comparator()

    # Generate 2 contrasting scenarios for the same parcel
    scen_res, _ = generator.generate_scenario_for_typology(
        parcel_id="comp_parcel_01",
        parcel_name="Comparison Parcel",
        center_lat=18.5204,
        center_lng=73.8567,
        area_acres=2.0,
        road_width_m=18.0,
        zone=LandUseZone.COMMERCIAL_C2,
        authority=PlanningAuthority.PMC,
        typology=BuildingTypologyEnum.RESIDENTIAL_STANDARD,
    )
    scen_comm, _ = generator.generate_scenario_for_typology(
        parcel_id="comp_parcel_01",
        parcel_name="Comparison Parcel",
        center_lat=18.5204,
        center_lng=73.8567,
        area_acres=2.0,
        road_width_m=18.0,
        zone=LandUseZone.COMMERCIAL_C2,
        authority=PlanningAuthority.PMC,
        typology=BuildingTypologyEnum.COMMERCIAL_OFFICE,
    )

    report = comparator.compare_scenarios(
        parcel_id="comp_parcel_01",
        scenarios=[scen_res, scen_comm],
        objective="BALANCED",
    )

    assert report.parcel_id == "comp_parcel_01"
    assert len(report.scenarios) == 2
    assert len(report.ranked_scenarios) == 2
    assert report.recommended_scenario_id is not None
    assert len(report.comparison_metrics) >= 8
    assert "Evaluated 2 candidate development scenarios" in report.trade_off_analysis


# ═══════════════════════════════════════════════════════════════════════
# 5. SQLITE PERSISTENCE & REVISION BRANCHING TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_scenario_repository_crud_and_branching():
    """Verify SQLite scenario storage, version branching, block editing, and retrieval."""
    repo = get_scenario_repository()
    generator = get_scenario_generator()

    scen, _ = generator.generate_scenario_for_typology(
        parcel_id="repo_parcel_01",
        parcel_name="Persistence Test Parcel",
        center_lat=18.5204,
        center_lng=73.8567,
        area_acres=1.5,
        road_width_m=15.0,
        zone=LandUseZone.R2_RESIDENTIAL,
        authority=PlanningAuthority.PMC,
        typology=BuildingTypologyEnum.RESIDENTIAL_STANDARD,
    )

    # 1. Save and Retrieve
    repo.save_scenario(scen)
    fetched = repo.get_scenario(scen.scenario_id)
    assert fetched is not None
    assert fetched.scenario_id == scen.scenario_id
    assert fetched.parcel_id == "repo_parcel_01"
    assert len(fetched.blocks) == len(scen.blocks)

    # 2. List scenarios for parcel
    parcel_scenarios = repo.list_scenarios_for_parcel("repo_parcel_01")
    assert any(s.scenario_id == scen.scenario_id for s in parcel_scenarios)

    # 3. Duplicate / Branch revision
    cloned = repo.duplicate_scenario(scen.scenario_id, "Cloned Branch Revision")
    assert cloned is not None
    assert cloned.scenario_id != scen.scenario_id
    assert cloned.parent_scenario_id == scen.scenario_id
    assert cloned.version == scen.version + 1

    # 4. Update blocks in cloned scenario
    if cloned.blocks:
        b0_id = cloned.blocks[0].block_id
        orig_floors = cloned.blocks[0].floor_count
        updated = repo.update_scenario_blocks(
            scenario_id=cloned.scenario_id,
            block_updates=[{"block_id": b0_id, "floor_count": orig_floors + 2}],
        )
        assert updated is not None
        assert updated.blocks[0].floor_count == orig_floors + 2
        assert updated.total_bua_sqm > cloned.total_bua_sqm


# ═══════════════════════════════════════════════════════════════════════
# 6. REST API ENDPOINT INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_api_typologies_endpoints():
    """Verify GET /api/development/typologies and GET /api/development/typologies/{typology}."""
    resp = client.get("/api/development/typologies")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 9

    single_resp = client.get("/api/development/typologies/COMMERCIAL_OFFICE")
    assert single_resp.status_code == 200
    single_data = single_resp.json()
    assert single_data["typology"] == "COMMERCIAL_OFFICE"
    assert single_data["floor_to_floor_height_m"] == 3.85


def test_api_regulatory_profile_endpoint():
    """Verify GET /api/development/parcels/{parcel_id}/regulatory-profile."""
    resp = client.get("/api/development/parcels/pune-kharadi-01/regulatory-profile?road_width_m=18.0")
    assert resp.status_code == 200
    data = resp.json()
    assert data["parcel_id"] == "pune-kharadi-01"
    assert "fsi_entitlements" in data
    assert "setbacks" in data
    assert "coverage_norms" in data
    assert "height_restrictions" in data


def test_api_scenario_generation_and_massing():
    """Verify POST /api/development/scenarios/generate and massing GeoJSON retrieval."""
    gen_payload = {
        "parcel_id": "pune-hinjawadi-02",
        "typologies": ["COMMERCIAL_OFFICE"],
        "target_road_width_m": 24.0,
    }
    resp = client.post("/api/development/scenarios/generate", json=gen_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["scenarios_count"] >= 1
    first_result = data["results"][0]
    scen_id = first_result["scenario"]["scenario_id"]

    # Verify MapLibre Massing GeoJSON endpoint
    massing_resp = client.post(f"/api/development/massing/generate?scenario_id={scen_id}")
    assert massing_resp.status_code == 200
    geo_data = massing_resp.json()
    assert geo_data["scenario_id"] == scen_id
    assert "feature_collection" in geo_data
    assert len(geo_data["feature_collection"]["features"]) >= 1

    # Verify Validation endpoint
    val_resp = client.post(f"/api/development/scenarios/validate?scenario_id={scen_id}")
    assert val_resp.status_code == 200
    val_data = val_resp.json()
    assert "status" in val_data
    assert "is_compliant" in val_data

    # Verify Compare endpoint
    comp_resp = client.post(
        "/api/development/scenarios/compare",
        json={"parcel_id": "pune-hinjawadi-02", "scenario_ids": [scen_id], "optimization_objective": "MAX_YIELD"},
    )
    assert comp_resp.status_code == 200
    comp_data = comp_resp.json()
    assert comp_data["parcel_id"] == "pune-hinjawadi-02"
    assert len(comp_data["ranked_scenarios"]) >= 1
