"""
Phase 07.3 — Building Typology Registry & Engineering Parameters.
Provides authoritative physical, architectural, and statutory parameters for 9 building typologies
conforming to NBC 2016, Maharashtra UDCPR 2020, and Pune Metropolitan Region engineering benchmarks.
"""

from __future__ import annotations

import logging
from typing import Dict, List, Optional, Union

from .schemas import (
    BuildingTypologyEnum,
    LandUseZone,
    TypologyParameters,
)

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════
# 1. CANONICAL TYPOLOGY PARAMETER DICTIONARY
# ═══════════════════════════════════════════════════════════════════════

TYPOLOGY_DEFINITIONS: Dict[BuildingTypologyEnum, TypologyParameters] = {
    BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE: TypologyParameters(
        typology=BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE,
        typology_label="Affordable / PMAY Housing",
        description="High-density, cost-optimized residential development conforming to PMAY and UDCPR Chapter 12 incentives.",
        floor_to_floor_height_m=2.95,
        typical_floor_plate_min_sqm=500.0,
        typical_floor_plate_max_sqm=900.0,
        core_circulation_pct=12.0,
        efficiency_ratio=0.82,
        parking_norm_ecs_per_100sqm=0.80,
        parking_norm_description="0.5 4-wheeler bay per 1BHK unit (approx 0.8 ECS / 100 sqm BUA per UDCPR Table 11-A)",
        max_typical_floors=22,
        target_coverage_pct=40.0,
        structural_system="RCC Monolithic Aluform (Mivan) / Precast Shear Walls",
        mep_complexity="LOW",
        indicative_cost_per_sqft=2400.0,
        construction_speed_months_base=18,
        color_hex="#38BDF8",  # Sky Blue
        statutory_standard="NBC 2016 Part 3 / UDCPR 2020 Clause 12.1",
        provenance_tag="PMRDA Affordable Housing Guidelines & CREDAI Pune Index 2026",
        is_user_configurable=True,
    ),
    BuildingTypologyEnum.RESIDENTIAL_STANDARD: TypologyParameters(
        typology=BuildingTypologyEnum.RESIDENTIAL_STANDARD,
        typology_label="Mid-Market Residential Apartments",
        description="Standard 2BHK/3BHK multi-storey residential towers with podium parking and clubhouse amenities.",
        floor_to_floor_height_m=3.10,
        typical_floor_plate_min_sqm=650.0,
        typical_floor_plate_max_sqm=1200.0,
        core_circulation_pct=14.0,
        efficiency_ratio=0.78,
        parking_norm_ecs_per_100sqm=1.25,
        parking_norm_description="1.0 bay per unit + 10% visitor parking (UDCPR Table 11-A)",
        max_typical_floors=28,
        target_coverage_pct=35.0,
        structural_system="RCC Framed Structure with AAC block infill",
        mep_complexity="MEDIUM",
        indicative_cost_per_sqft=3100.0,
        construction_speed_months_base=24,
        color_hex="#2563EB",  # Royal Blue
        statutory_standard="NBC 2016 Part 4 / UDCPR 2020 Clause 6.1",
        provenance_tag="CREDAI-MCHI Pune Benchmark Cost Schedule Q4-2026",
        is_user_configurable=True,
    ),
    BuildingTypologyEnum.RESIDENTIAL_PREMIUM: TypologyParameters(
        typology=BuildingTypologyEnum.RESIDENTIAL_PREMIUM,
        typology_label="Premium / Luxury High-Rise Living",
        description="Low-density high-rise towers with large floor plates, 3.4m clear ceiling heights, and double-height lobbies.",
        floor_to_floor_height_m=3.40,
        typical_floor_plate_min_sqm=800.0,
        typical_floor_plate_max_sqm=1500.0,
        core_circulation_pct=16.0,
        efficiency_ratio=0.74,
        parking_norm_ecs_per_100sqm=2.00,
        parking_norm_description="2.0 covered bays per unit + 20% visitor parking (UDCPR Clause 11.2)",
        max_typical_floors=36,
        target_coverage_pct=30.0,
        structural_system="Post-Tensioned Flat Slabs with Central Shear Core",
        mep_complexity="HIGH",
        indicative_cost_per_sqft=4200.0,
        construction_speed_months_base=30,
        color_hex="#4F46E5",  # Indigo
        statutory_standard="NBC 2016 Part 4 (High-Rise Code) / UDCPR 2020",
        provenance_tag="Knight Frank / JLL Pune Luxury Housing Monitor 2026",
        is_user_configurable=True,
    ),
    BuildingTypologyEnum.COMMERCIAL_OFFICE: TypologyParameters(
        typology=BuildingTypologyEnum.COMMERCIAL_OFFICE,
        typology_label="Grade-A Commercial / IT Park",
        description="Large floor-plate Grade-A tech park with high-efficiency central core, high-speed elevators, and VRV/chiller HVAC.",
        floor_to_floor_height_m=3.85,
        typical_floor_plate_min_sqm=1200.0,
        typical_floor_plate_max_sqm=2800.0,
        core_circulation_pct=18.0,
        efficiency_ratio=0.76,
        parking_norm_ecs_per_100sqm=2.50,
        parking_norm_description="1 ECS per 40 sqm built-up area (UDCPR Chapter 10 IT-ITeS DCR)",
        max_typical_floors=20,
        target_coverage_pct=45.0,
        structural_system="Composite Steel-Concrete / PT Slabs with Glass Curtain Wall",
        mep_complexity="HIGH",
        indicative_cost_per_sqft=3600.0,
        construction_speed_months_base=24,
        color_hex="#0D9488",  # Teal
        statutory_standard="NBC 2016 Part 4 & Part 8 / UDCPR Chapter 10",
        provenance_tag="MIDC IT Policy 2023 & PMC Commercial Development Rules",
        is_user_configurable=True,
    ),
    BuildingTypologyEnum.RETAIL_COMMERCIAL: TypologyParameters(
        typology=BuildingTypologyEnum.RETAIL_COMMERCIAL,
        typology_label="Retail Mall / Commercial Strip",
        description="High footfall retail podium with central atrium, multiplex shell, and expansive street frontage.",
        floor_to_floor_height_m=4.50,
        typical_floor_plate_min_sqm=1500.0,
        typical_floor_plate_max_sqm=4000.0,
        core_circulation_pct=22.0,
        efficiency_ratio=0.68,
        parking_norm_ecs_per_100sqm=3.33,
        parking_norm_description="1 ECS per 30 sqm built-up area (UDCPR Table 11-A Commercial)",
        max_typical_floors=5,
        target_coverage_pct=50.0,
        structural_system="Wide-span RCC with PT Slabs and Structural Glazing",
        mep_complexity="VERY_HIGH",
        indicative_cost_per_sqft=3400.0,
        construction_speed_months_base=20,
        color_hex="#EA580C",  # Orange
        statutory_standard="UDCPR 2020 Clause 6.1 / NBC 2016 Group F (Mercantile)",
        provenance_tag="UDCPR Table 11-A Retail Parking and Circulation Standards",
        is_user_configurable=True,
    ),
    BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING: TypologyParameters(
        typology=BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING,
        typology_label="Light Industrial & Precision Manufacturing Shed",
        description="Heavy-duty production bay with EOT crane provisions, 8.0m clear height, and heavy industrial floor loading (30 kN/sqm).",
        floor_to_floor_height_m=7.20,
        typical_floor_plate_min_sqm=2000.0,
        typical_floor_plate_max_sqm=8000.0,
        core_circulation_pct=8.0,
        efficiency_ratio=0.88,
        parking_norm_ecs_per_100sqm=1.00,
        parking_norm_description="1 ECS per 100 sqm + mandatory 1 heavy truck bay per 1,000 sqm (MIDC DCR Clause 18)",
        max_typical_floors=2,
        target_coverage_pct=50.0,
        structural_system="Pre-Engineered Building (PEB) Structural Steel Frame with Galvalume Sheeting",
        mep_complexity="MEDIUM",
        indicative_cost_per_sqft=2200.0,
        construction_speed_months_base=12,
        color_hex="#475569",  # Slate
        statutory_standard="MIDC DCR 2020 / Factories Act 1948 / NBC 2016 Group G",
        provenance_tag="MIDC Chakan Industrial Engineering Guidelines 2026",
        is_user_configurable=True,
    ),
    BuildingTypologyEnum.WAREHOUSE_LOGISTICS: TypologyParameters(
        typology=BuildingTypologyEnum.WAREHOUSE_LOGISTICS,
        typology_label="Grade-A Logistics & Distribution Facility",
        description="High-cube warehousing with 10.5m clear eave height, FM2 grade floor flatness, hydraulic dock levellers, and ESFR sprinklers.",
        floor_to_floor_height_m=10.50,
        typical_floor_plate_min_sqm=3000.0,
        typical_floor_plate_max_sqm=15000.0,
        core_circulation_pct=6.0,
        efficiency_ratio=0.92,
        parking_norm_ecs_per_100sqm=0.75,
        parking_norm_description="1 heavy truck bay per 800 sqm BUA + 1 ECS per 150 sqm for administrative staff (PMRDA Logistics Policy)",
        max_typical_floors=1,
        target_coverage_pct=50.0,
        structural_system="Long-span PEB with FM2 Heavy Duty Laser Screed Flooring",
        mep_complexity="LOW",
        indicative_cost_per_sqft=1900.0,
        construction_speed_months_base=10,
        color_hex="#D97706",  # Amber
        statutory_standard="PMRDA Logistics Policy 2023 / NBC 2016 Group H (Storage)",
        provenance_tag="PMRDA Warehousing & Logistics Zoning Norms 2026",
        is_user_configurable=True,
    ),
    BuildingTypologyEnum.MIXED_USE_INTEGRATED: TypologyParameters(
        typology=BuildingTypologyEnum.MIXED_USE_INTEGRATED,
        typology_label="Integrated Mixed-Use Podium & Towers",
        description="Multi-functional integrated development featuring ground & podium retail/F&B surmounted by independent residential and commercial towers.",
        floor_to_floor_height_m=3.50,
        typical_floor_plate_min_sqm=1000.0,
        typical_floor_plate_max_sqm=3000.0,
        core_circulation_pct=16.0,
        efficiency_ratio=0.75,
        parking_norm_ecs_per_100sqm=1.80,
        parking_norm_description="Blended parking: 1.5 ECS/100sqm residential + 2.5 ECS/100sqm commercial podium (UDCPR Clause 11.1)",
        max_typical_floors=30,
        target_coverage_pct=45.0,
        structural_system="RCC Transfer Slab on Podium + Dual Core Tower Structure",
        mep_complexity="VERY_HIGH",
        indicative_cost_per_sqft=3800.0,
        construction_speed_months_base=30,
        color_hex="#9333EA",  # Purple
        statutory_standard="UDCPR 2020 Clause 6.1 & Chapter 10 / NBC 2016",
        provenance_tag="PMRDA Urban TOD & Mixed Use Feasibility Norms 2026",
        is_user_configurable=True,
    ),
    BuildingTypologyEnum.INSTITUTIONAL: TypologyParameters(
        typology=BuildingTypologyEnum.INSTITUTIONAL,
        typology_label="Institutional / Healthcare / Educational",
        description="Public/semi-public campus building with wide corridors (min 2.4m), barrier-free accessibility (NBC Part 3), and robust fire evacuation.",
        floor_to_floor_height_m=3.60,
        typical_floor_plate_min_sqm=800.0,
        typical_floor_plate_max_sqm=2000.0,
        core_circulation_pct=18.0,
        efficiency_ratio=0.72,
        parking_norm_ecs_per_100sqm=1.20,
        parking_norm_description="1 ECS per 80 sqm built-up area (UDCPR Table 11-A Institutional)",
        max_typical_floors=8,
        target_coverage_pct=40.0,
        structural_system="RCC Earthquake-Resistant Framed Structure (IS 13920:2016)",
        mep_complexity="HIGH",
        indicative_cost_per_sqft=2800.0,
        construction_speed_months_base=18,
        color_hex="#059669",  # Emerald Green
        statutory_standard="NBC 2016 Part 4 / UDCPR 2020 Chapter 8 (Public & Semi-Public)",
        provenance_tag="UDCPR 2020 Chapter 8 Institutional Guidelines",
        is_user_configurable=True,
    ),
}


# ═══════════════════════════════════════════════════════════════════════
# 2. TYPOLOGY REGISTRY CLASS
# ═══════════════════════════════════════════════════════════════════════

class BuildingTypologyRegistry:
    """Registry and lookup service for building typology architectural specifications."""

    def __init__(self) -> None:
        self._typologies: Dict[BuildingTypologyEnum, TypologyParameters] = dict(TYPOLOGY_DEFINITIONS)

    def get_typology(self, typology: Union[BuildingTypologyEnum, str]) -> TypologyParameters:
        """Retrieve typology parameters by enum or string key."""
        if isinstance(typology, str):
            try:
                typology = BuildingTypologyEnum(typology)
            except ValueError:
                logger.warning(f"Unknown typology string '{typology}'; defaulting to RESIDENTIAL_STANDARD")
                typology = BuildingTypologyEnum.RESIDENTIAL_STANDARD

        if typology in self._typologies:
            return self._typologies[typology]
        return self._typologies[BuildingTypologyEnum.RESIDENTIAL_STANDARD]

    def list_all_typologies(self) -> List[TypologyParameters]:
        """Return all 9 registered typology parameter models."""
        return list(self._typologies.values())

    def get_permissible_typologies_for_zone(self, zone: LandUseZone) -> List[BuildingTypologyEnum]:
        """
        Return permissible building typologies for a given statutory land use zone.
        """
        if zone in (LandUseZone.R1_RESIDENTIAL,):
            return [
                BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE,
                BuildingTypologyEnum.RESIDENTIAL_STANDARD,
                BuildingTypologyEnum.INSTITUTIONAL,
            ]
        elif zone in (LandUseZone.R2_RESIDENTIAL,):
            return [
                BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE,
                BuildingTypologyEnum.RESIDENTIAL_STANDARD,
                BuildingTypologyEnum.RESIDENTIAL_PREMIUM,
                BuildingTypologyEnum.COMMERCIAL_OFFICE,
                BuildingTypologyEnum.RETAIL_COMMERCIAL,
                BuildingTypologyEnum.MIXED_USE_INTEGRATED,
                BuildingTypologyEnum.INSTITUTIONAL,
            ]
        elif zone in (LandUseZone.COMMERCIAL_C1, LandUseZone.COMMERCIAL_C2):
            return [
                BuildingTypologyEnum.COMMERCIAL_OFFICE,
                BuildingTypologyEnum.RETAIL_COMMERCIAL,
                BuildingTypologyEnum.MIXED_USE_INTEGRATED,
                BuildingTypologyEnum.RESIDENTIAL_PREMIUM,
                BuildingTypologyEnum.INSTITUTIONAL,
            ]
        elif zone in (LandUseZone.INDUSTRIAL_I1,):
            return [
                BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING,
                BuildingTypologyEnum.WAREHOUSE_LOGISTICS,
                BuildingTypologyEnum.COMMERCIAL_OFFICE,
            ]
        elif zone in (LandUseZone.INDUSTRIAL_I2,):
            return [
                BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING,
                BuildingTypologyEnum.WAREHOUSE_LOGISTICS,
            ]
        elif zone in (LandUseZone.PUBLIC_SEMI_PUBLIC,):
            return [
                BuildingTypologyEnum.INSTITUTIONAL,
                BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE,
            ]
        else:
            # Fallback for Agricultural or buffer zones (restricted)
            return [BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE]


# Global singleton instance
_typology_registry: Optional[BuildingTypologyRegistry] = None


def get_typology_registry() -> BuildingTypologyRegistry:
    """Obtain or initialize the singleton BuildingTypologyRegistry."""
    global _typology_registry
    if _typology_registry is None:
        _typology_registry = BuildingTypologyRegistry()
    return _typology_registry

