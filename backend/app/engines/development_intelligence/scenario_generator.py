"""
Phase 07.3 — Scenario Generator Engine.
Synthesizes compliant, multi-block development scenarios for analyzed parcels,
calculating statutory BUA entitlements, footprint massing, parking norms, and indicative costings.
"""

from __future__ import annotations

import datetime
import hashlib
import logging
import math
import uuid
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.geospatial.coordinate_transform import SQ_METERS_PER_ACRE
from .building_typology import BuildingTypologyRegistry, get_typology_registry
from .config import SQFT_PER_SQM
from .massing_engine import Conceptual3DMassingEngine, get_massing_engine
from .regulatory_engine import DevelopmentRegulatoryEngine, get_regulatory_engine
from .scenario_validator import DevelopmentScenarioValidator, get_scenario_validator
from .schemas import (
    BuildingBlockMassing,
    BuildingTypologyEnum,
    DevelopmentScenario,
    LandUseZone,
    MassingBlockType,
    PlanningAuthority,
    RegulatoryProfileResponse,
    ScenarioGenerateRequest,
    ScenarioValidationStatus,
    TypologyParameters,
)

logger = logging.getLogger(__name__)


class DevelopmentScenarioGenerator:
    """
    Transforms parcel spatial data and statutory regulations into configured development scenarios.
    """

    def __init__(
        self,
        typology_registry: Optional[BuildingTypologyRegistry] = None,
        regulatory_engine: Optional[DevelopmentRegulatoryEngine] = None,
        massing_engine: Optional[Conceptual3DMassingEngine] = None,
        scenario_validator: Optional[DevelopmentScenarioValidator] = None,
    ) -> None:
        self.typology_registry = typology_registry or get_typology_registry()
        self.regulatory_engine = regulatory_engine or get_regulatory_engine()
        self.massing_engine = massing_engine or get_massing_engine()
        self.validator = scenario_validator or get_scenario_validator()

    def generate_scenario_for_typology(
        self,
        parcel_id: str,
        parcel_name: str,
        center_lat: float,
        center_lng: float,
        area_acres: float,
        road_width_m: float,
        zone: LandUseZone,
        authority: PlanningAuthority,
        typology: BuildingTypologyEnum,
        scenario_name: Optional[str] = None,
        fsi_override: Optional[float] = None,
        existing_geojson_polygon: Optional[Dict[str, Any]] = None,
    ) -> Tuple[DevelopmentScenario, Any]:
        """
        Generate a single development scenario for a given parcel and building typology.
        """
        # 1. Obtain statutory regulatory profile
        reg_profile: RegulatoryProfileResponse = self.regulatory_engine.generate_regulatory_profile(
            parcel_id=parcel_id,
            parcel_name=parcel_name,
            lat=center_lat,
            lng=center_lng,
            road_width_m=road_width_m,
            plot_area_sqm=area_acres * SQ_METERS_PER_ACRE,
            zone_hint=str(zone),
        )

        # 2. Derive net developable plot area
        gross_plot_area_sqm = round(area_acres * SQ_METERS_PER_ACRE, 2)

        # Statutory deductions (Amenity space 5% for plots >= 1.0 ha / 10,000 sqm)
        amenity_deduction_sqm = (
            gross_plot_area_sqm * 0.05 if gross_plot_area_sqm >= 10000.0 else 0.0
        )
        road_widening_deduction_sqm = 0.0  # Assumes parcel fronts planned road width
        net_plot_area_sqm = round(
            gross_plot_area_sqm - amenity_deduction_sqm - road_widening_deduction_sqm, 2
        )

        # 3. Determine FSI and Target Built-Up Area
        if fsi_override and fsi_override > 0:
            target_fsi = fsi_override
        else:
            target_fsi = reg_profile.fsi_entitlements.total_maximum_potential_fsi

        max_statutory_bua_sqm = round(net_plot_area_sqm * target_fsi, 2)

        # 4. Typology specs and Footprint configuration
        typ_params: TypologyParameters = self.typology_registry.get_typology(typology)
        max_cov_pct = reg_profile.coverage_norms.max_permissible_coverage_pct
        target_cov_pct = min(max_cov_pct, typ_params.target_coverage_pct)
        max_ground_footprint_sqm = round(net_plot_area_sqm * (target_cov_pct / 100.0), 2)

        # 5. Building block decomposition (stable deterministic scenario ID per configuration)
        sig_key = f"{parcel_id}|{typology.value if hasattr(typology, 'value') else typology}|{round(road_width_m, 2)}|{round(target_fsi, 4)}|{round(area_acres, 4)}|{scenario_name or ''}"
        scenario_id = f"scen_{hashlib.sha256(sig_key.encode('utf-8')).hexdigest()[:8]}"
        blocks_data = self._decompose_into_building_blocks(
            scenario_id=scenario_id,
            typology=typology,
            typ_params=typ_params,
            target_bua_sqm=max_statutory_bua_sqm,
            max_ground_footprint_sqm=max_ground_footprint_sqm,
            max_height_m=reg_profile.height_restrictions.max_permissible_height_m,
            net_plot_area_sqm=net_plot_area_sqm,
        )

        # 6. Generate 3D massing geometries via MassingEngine
        building_blocks, massing_geojson = self.massing_engine.generate_massing(
            parcel_id=parcel_id,
            scenario_id=scenario_id,
            center_lat=center_lat,
            center_lng=center_lng,
            gross_plot_area_sqm=gross_plot_area_sqm,
            net_plot_area_sqm=net_plot_area_sqm,
            setbacks=reg_profile.setbacks,
            blocks_data=blocks_data,
            existing_geojson_polygon=existing_geojson_polygon,
        )

        # 7. Aggregate achieved metrics
        total_footprint_sqm = sum(b.footprint_sqm for b in building_blocks)
        total_bua_sqm = sum(b.gross_floor_area_sqm for b in building_blocks)
        total_bua_sqft = round(total_bua_sqm * SQFT_PER_SQM, 2)
        achieved_fsi = round(total_bua_sqm / max(1.0, net_plot_area_sqm), 3)
        achieved_cov_pct = round((total_footprint_sqm / max(1.0, net_plot_area_sqm)) * 100.0, 2)

        open_space_sqm = round(max(0.0, net_plot_area_sqm - total_footprint_sqm), 2)
        open_space_pct = round((open_space_sqm / max(1.0, net_plot_area_sqm)) * 100.0, 2)
        mandatory_rg_provided_sqm = round(net_plot_area_sqm * 0.10, 2)

        # Parking calculations
        parking_bays_required = math.ceil((total_bua_sqm / 100.0) * typ_params.parking_norm_ecs_per_100sqm)
        parking_bays_provided = parking_bays_required  # Assumes standard podium/basement allocation

        # Cost & Schedule estimation
        cost_per_sqft = typ_params.indicative_cost_per_sqft
        estimated_cost_crore = round((total_bua_sqft * cost_per_sqft) / 10_000_000.0, 2)
        max_floors = max([b.floor_count for b in building_blocks], default=1)
        estimated_duration_months = typ_params.construction_speed_months_base + max(0, (max_floors - 10) * 1)

        # Statutory comparison & Headroom metrics
        statutory_max_bua_sqft = round(max_statutory_bua_sqm * SQFT_PER_SQM, 2)
        fsi_headroom = round(max(0.0, target_fsi - achieved_fsi), 3)
        fsi_headroom_sqft = round(max(0.0, statutory_max_bua_sqft - total_bua_sqft), 2)
        fsi_eff_pct = round((achieved_fsi / max(0.01, target_fsi)) * 100.0, 1)
        rationale_note = (
            f"Statutory permissible ceiling under UDCPR 2020 is {target_fsi:.2f} FSI ({statutory_max_bua_sqft:,.0f} sq.ft.). "
            f"Achieved design massing consumes {achieved_fsi:.3f} FSI ({total_bua_sqft:,.0f} sq.ft. / {total_bua_sqm:,.0f} m²) across "
            f"{len(building_blocks)} blocks respecting {achieved_cov_pct:.1f}% ground coverage limits, mandatory setbacks, and open spaces. "
            f"Unconsumed FSI headroom of +{fsi_headroom:.3f} FSI (+{fsi_headroom_sqft:,.0f} sq.ft.) remains available for vertical expansion."
        )

        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        scen_name = scenario_name or f"{typ_params.typology_label} Feasibility Scenario"

        scenario = DevelopmentScenario(
            scenario_id=scenario_id,
            parcel_id=parcel_id,
            parent_scenario_id=None,
            version=1,
            scenario_name=scen_name,
            typology=typology,
            description=(
                f"{len(building_blocks)} building blocks with {total_bua_sqft:,.0f} sq.ft BUA. "
                f"Achieved FSI: {achieved_fsi:.2f} (Permissible: {target_fsi:.2f}). "
                f"Coverage: {achieved_cov_pct:.1f}%."
            ),
            blocks=building_blocks,
            gross_plot_area_sqm=gross_plot_area_sqm,
            net_plot_area_sqm=net_plot_area_sqm,
            total_bua_sqm=round(total_bua_sqm, 2),
            total_bua_sqft=total_bua_sqft,
            achieved_fsi=achieved_fsi,
            total_footprint_sqm=round(total_footprint_sqm, 2),
            ground_coverage_pct=achieved_cov_pct,
            open_space_sqm=open_space_sqm,
            open_space_pct=open_space_pct,
            mandatory_rg_provided_sqm=mandatory_rg_provided_sqm,
            parking_bays_required=parking_bays_required,
            parking_bays_provided=parking_bays_provided,
            estimated_cost_crore=estimated_cost_crore,
            estimated_duration_months=estimated_duration_months,
            validation_status=ScenarioValidationStatus.WITHIN_INDICATIVE_LIMITS,
            validation_messages=[],
            is_statutory_compliant=True,
            permissible_fsi=target_fsi,
            statutory_max_bua_sqm=max_statutory_bua_sqm,
            statutory_max_bua_sqft=statutory_max_bua_sqft,
            fsi_headroom=fsi_headroom,
            fsi_headroom_sqft=fsi_headroom_sqft,
            fsi_consumption_efficiency_pct=fsi_eff_pct,
            statutory_comparison_rationale=rationale_note,
            created_at=now_iso,
            updated_at=now_iso,
            created_by="QuantumEstateX_Engine",
        )

        # 8. Run Scenario Validator
        val_result = self.validator.validate_scenario(scenario, reg_profile)
        scenario.validation_status = val_result.status
        scenario.is_statutory_compliant = val_result.is_compliant
        scenario.validation_messages = val_result.violations + val_result.warnings

        return scenario, massing_geojson

    def generate_alternative_scenarios(
        self,
        parcel_id: str,
        parcel_name: str,
        center_lat: float,
        center_lng: float,
        area_acres: float,
        road_width_m: float,
        zone: LandUseZone,
        authority: PlanningAuthority,
        requested_typologies: Optional[List[BuildingTypologyEnum]] = None,
        existing_geojson_polygon: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[DevelopmentScenario, Any]]:
        """
        Generate multiple alternative scenarios for a parcel across permissible typologies.
        """
        if not requested_typologies:
            requested_typologies = self.typology_registry.get_permissible_typologies_for_zone(zone)

        results: List[Tuple[DevelopmentScenario, Any]] = []
        for typ in requested_typologies[:4]:  # Generate up to 4 viable scenarios
            try:
                scen, geojson = self.generate_scenario_for_typology(
                    parcel_id=parcel_id,
                    parcel_name=parcel_name,
                    center_lat=center_lat,
                    center_lng=center_lng,
                    area_acres=area_acres,
                    road_width_m=road_width_m,
                    zone=zone,
                    authority=authority,
                    typology=typ,
                    existing_geojson_polygon=existing_geojson_polygon,
                )
                results.append((scen, geojson))
            except Exception as e:
                logger.error(f"Failed to generate scenario for {typ}: {e}", exc_info=True)

        return results

    def _decompose_into_building_blocks(
        self,
        scenario_id: str,
        typology: BuildingTypologyEnum,
        typ_params: TypologyParameters,
        target_bua_sqm: float,
        max_ground_footprint_sqm: float,
        max_height_m: float,
        net_plot_area_sqm: float,
    ) -> List[Dict[str, Any]]:
        """
        Determine realistic block configuration (floors, plate size, count) based on typology and site envelope.
        """
        f2f = typ_params.floor_to_floor_height_m
        height_capped_floors = max(1, int(max_height_m / f2f))
        effective_max_floors = min(typ_params.max_typical_floors, height_capped_floors)

        blocks_data: List[Dict[str, Any]] = []

        if typology in (BuildingTypologyEnum.WAREHOUSE_LOGISTICS,):
            # Single large logistics bay
            footprint = min(max_ground_footprint_sqm * 0.95, target_bua_sqm)
            blocks_data.append({
                "block_id": f"{scenario_id}_logistics_shed",
                "block_name": "Logistics Distribution Bay",
                "block_type": MassingBlockType.LOGISTICS_BAY,
                "floor_count": 1,
                "floor_to_floor_height_m": f2f,
                "footprint_sqm": footprint,
                "aspect_ratio": 1.6,
                "typology": typology,
                "color_hex": typ_params.color_hex,
                "efficiency_pct": typ_params.efficiency_ratio * 100.0,
            })

        elif typology in (BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING,):
            # Production Shed + Admin Utility
            shed_fp = min(max_ground_footprint_sqm * 0.85, target_bua_sqm * 0.85)
            admin_fp = min(max_ground_footprint_sqm * 0.15, 400.0)
            blocks_data.append({
                "block_id": f"{scenario_id}_mfg_shed",
                "block_name": "Industrial Production Shed",
                "block_type": MassingBlockType.MANUFACTURING_SHED,
                "floor_count": 1,
                "floor_to_floor_height_m": f2f,
                "footprint_sqm": shed_fp,
                "aspect_ratio": 1.5,
                "typology": typology,
                "color_hex": typ_params.color_hex,
                "efficiency_pct": 90.0,
            })
            if net_plot_area_sqm >= 4000.0:
                blocks_data.append({
                    "block_id": f"{scenario_id}_admin_block",
                    "block_name": "Administrative & Utilities Office",
                    "block_type": MassingBlockType.OFFICE_BLOCK,
                    "floor_count": 2,
                    "floor_to_floor_height_m": 3.60,
                    "footprint_sqm": admin_fp,
                    "aspect_ratio": 1.2,
                    "typology": typology,
                    "color_hex": "#64748B",
                    "efficiency_pct": 80.0,
                })

        elif typology in (BuildingTypologyEnum.MIXED_USE_INTEGRATED,):
            # Podium + 2 Towers (Commercial & Residential)
            podium_fp = min(max_ground_footprint_sqm * 0.90, target_bua_sqm * 0.30)
            tower_bua = target_bua_sqm - podium_fp * 2
            t1_floors = min(effective_max_floors, 22)
            t1_fp = min(900.0, tower_bua * 0.55 / max(1, t1_floors))
            t2_floors = min(effective_max_floors, 18)
            t2_fp = min(800.0, tower_bua * 0.45 / max(1, t2_floors))

            blocks_data.append({
                "block_id": f"{scenario_id}_tower_res",
                "block_name": "Residential Tower A",
                "block_type": MassingBlockType.RESIDENTIAL_BLOCK,
                "floor_count": t1_floors,
                "floor_to_floor_height_m": 3.20,
                "footprint_sqm": t1_fp,
                "aspect_ratio": 1.3,
                "typology": typology,
                "color_hex": "#2563EB",
                "efficiency_pct": 78.0,
            })
            blocks_data.append({
                "block_id": f"{scenario_id}_tower_comm",
                "block_name": "Commercial Office Tower B",
                "block_type": MassingBlockType.OFFICE_BLOCK,
                "floor_count": t2_floors,
                "floor_to_floor_height_m": 3.85,
                "footprint_sqm": t2_fp,
                "aspect_ratio": 1.2,
                "typology": typology,
                "color_hex": "#0D9488",
                "efficiency_pct": 76.0,
            })

        elif typology in (BuildingTypologyEnum.COMMERCIAL_OFFICE,):
            # 1 or 2 Grade-A office blocks
            plate_target = min(typ_params.typical_floor_plate_max_sqm, max(typ_params.typical_floor_plate_min_sqm, max_ground_footprint_sqm * 0.5))
            floors_needed = max(4, math.ceil(target_bua_sqm / max(1.0, plate_target)))
            if floors_needed <= effective_max_floors:
                actual_fp = min(plate_target, target_bua_sqm / max(1, floors_needed))
                blocks_data.append({
                    "block_id": f"{scenario_id}_office_t1",
                    "block_name": "Grade-A IT Tech Tower",
                    "block_type": MassingBlockType.OFFICE_BLOCK,
                    "floor_count": floors_needed,
                    "floor_to_floor_height_m": f2f,
                    "footprint_sqm": actual_fp,
                    "aspect_ratio": 1.4,
                    "typology": typology,
                    "color_hex": typ_params.color_hex,
                    "efficiency_pct": typ_params.efficiency_ratio * 100.0,
                })
            else:
                # 2 towers
                t1_floors = min(effective_max_floors, math.ceil(floors_needed / 2))
                t2_floors = min(effective_max_floors, max(4, floors_needed - t1_floors))
                fp1 = min(plate_target * 0.5, (target_bua_sqm * 0.5) / max(1, t1_floors))
                fp2 = min(plate_target * 0.5, (target_bua_sqm * 0.5) / max(1, t2_floors))
                blocks_data.append({
                    "block_id": f"{scenario_id}_office_t1",
                    "block_name": "IT Hub Tower 1",
                    "block_type": MassingBlockType.OFFICE_BLOCK,
                    "floor_count": t1_floors,
                    "floor_to_floor_height_m": f2f,
                    "footprint_sqm": fp1,
                    "aspect_ratio": 1.3,
                    "typology": typology,
                    "color_hex": typ_params.color_hex,
                    "efficiency_pct": typ_params.efficiency_ratio * 100.0,
                })
                blocks_data.append({
                    "block_id": f"{scenario_id}_office_t2",
                    "block_name": "IT Hub Tower 2",
                    "block_type": MassingBlockType.OFFICE_BLOCK,
                    "floor_count": t2_floors,
                    "floor_to_floor_height_m": f2f,
                    "footprint_sqm": fp2,
                    "aspect_ratio": 1.3,
                    "typology": typology,
                    "color_hex": typ_params.color_hex,
                    "efficiency_pct": typ_params.efficiency_ratio * 100.0,
                })

        else:
            # Residential or Institutional
            plate_target = min(
                typ_params.typical_floor_plate_max_sqm,
                max(typ_params.typical_floor_plate_min_sqm, max_ground_footprint_sqm * 0.45)
            )
            floors_needed = max(4, math.ceil(target_bua_sqm / max(1.0, plate_target)))
            if floors_needed <= effective_max_floors:
                actual_fp = min(plate_target, target_bua_sqm / max(1, floors_needed))
                blocks_data.append({
                    "block_id": f"{scenario_id}_tower_1",
                    "block_name": "Tower A",
                    "block_type": MassingBlockType.TOWER,
                    "floor_count": floors_needed,
                    "floor_to_floor_height_m": f2f,
                    "footprint_sqm": actual_fp,
                    "aspect_ratio": 1.3,
                    "typology": typology,
                    "color_hex": typ_params.color_hex,
                    "efficiency_pct": typ_params.efficiency_ratio * 100.0,
                })
            else:
                # 2 or 3 residential towers
                num_towers = 2 if floors_needed <= effective_max_floors * 2 else 3
                t_floors = min(effective_max_floors, math.ceil(floors_needed / num_towers))
                t_fp = min(plate_target, (target_bua_sqm / num_towers) / max(1, t_floors))
                for idx in range(num_towers):
                    letter = chr(65 + idx)  # A, B, C
                    blocks_data.append({
                        "block_id": f"{scenario_id}_tower_{letter.lower()}",
                        "block_name": f"Tower {letter}",
                        "block_type": MassingBlockType.TOWER,
                        "floor_count": max(4, t_floors),
                        "floor_to_floor_height_m": f2f,
                        "footprint_sqm": t_fp,
                        "aspect_ratio": 1.25,
                        "typology": typology,
                        "color_hex": typ_params.color_hex,
                        "efficiency_pct": typ_params.efficiency_ratio * 100.0,
                    })

        return blocks_data


# Global singleton
_scenario_generator: Optional[DevelopmentScenarioGenerator] = None


def get_scenario_generator() -> DevelopmentScenarioGenerator:
    """Obtain or initialize the singleton DevelopmentScenarioGenerator."""
    global _scenario_generator
    if _scenario_generator is None:
        _scenario_generator = DevelopmentScenarioGenerator()
    return _scenario_generator
