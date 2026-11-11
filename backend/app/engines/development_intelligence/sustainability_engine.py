"""
QUANTUM ESTATE X — DEVELOPMENT INTELLIGENCE ENGINE (PHASE 07.6)
Sustainability Engine: Water, Solar PV, Green Space & Construction Ecological Analytics
Complies with UDCPR Maharashtra 2020, NBC 2016, and GRIHA v2019 Norms.
"""

from typing import Dict, Any, List, Optional
import math
from .schemas import (
    DevelopmentScenario,
    BuildingTypologyEnum,
    WaterSustainabilityProfile,
    EnergySustainabilityProfile,
    GreenSpaceEnvironmentalProfile,
    ConstructionSustainabilityProfile,
    SustainabilityAssessmentResult
)


class SustainabilityEngine:
    """
    Evaluates ecological metrics, water balance, solar potential, open space compliance,
    and construction resource intensity for a development scenario.
    """

    def __init__(self):
        # Base typologies water demand norms (LPCD = Liters Per Capita per Day)
        # NBC 2016 / CPWD Norms
        self.water_norms = {
            BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE: {"domestic": 100.0, "flushing": 35.0, "density_sqm_per_capita": 20.0},
            BuildingTypologyEnum.RESIDENTIAL_STANDARD: {"domestic": 135.0, "flushing": 45.0, "density_sqm_per_capita": 25.0},
            BuildingTypologyEnum.RESIDENTIAL_PREMIUM: {"domestic": 150.0, "flushing": 50.0, "density_sqm_per_capita": 35.0},
            BuildingTypologyEnum.COMMERCIAL_OFFICE: {"domestic": 15.0, "flushing": 30.0, "density_sqm_per_capita": 10.0},
            BuildingTypologyEnum.RETAIL_COMMERCIAL: {"domestic": 15.0, "flushing": 25.0, "density_sqm_per_capita": 15.0},
            BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING: {"domestic": 25.0, "flushing": 20.0, "density_sqm_per_capita": 30.0},
            BuildingTypologyEnum.WAREHOUSE_LOGISTICS: {"domestic": 20.0, "flushing": 15.0, "density_sqm_per_capita": 45.0},
            BuildingTypologyEnum.MIXED_USE_INTEGRATED: {"domestic": 75.0, "flushing": 35.0, "density_sqm_per_capita": 18.0},
            BuildingTypologyEnum.INSTITUTIONAL: {"domestic": 45.0, "flushing": 25.0, "density_sqm_per_capita": 12.0},
        }

        # Energy Performance Index (EPI in kWh/m2/year) baseline by typology (ECBC / GRIHA)
        self.epi_baselines = {
            BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE: 45.0,
            BuildingTypologyEnum.RESIDENTIAL_STANDARD: 60.0,
            BuildingTypologyEnum.RESIDENTIAL_PREMIUM: 85.0,
            BuildingTypologyEnum.COMMERCIAL_OFFICE: 135.0,
            BuildingTypologyEnum.RETAIL_COMMERCIAL: 160.0,
            BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING: 80.0,
            BuildingTypologyEnum.WAREHOUSE_LOGISTICS: 50.0,
            BuildingTypologyEnum.MIXED_USE_INTEGRATED: 110.0,
            BuildingTypologyEnum.INSTITUTIONAL: 70.0,
        }

    def calculate_water_sustainability(
        self,
        scenario: DevelopmentScenario,
        daily_water_override_lpcd: Optional[float] = None,
        annual_rainfall_mm: float = 850.0
    ) -> WaterSustainabilityProfile:
        """
        Calculates occupancy, domestic & flushing water balance, rainwater harvesting potential,
        and mandatory STP effluent recycling.
        """
        typology = scenario.typology
        norm = self.water_norms.get(typology, {"domestic": 135.0, "flushing": 45.0, "density_sqm_per_capita": 25.0})
        bua_sqm = scenario.total_built_up_area_sqm or (scenario.gross_plot_area_sqm * scenario.fsi_consumed)

        # Occupancy estimation
        density = norm["density_sqm_per_capita"]
        estimated_occupancy = max(10, int(bua_sqm / density))

        domestic_lpcd = daily_water_override_lpcd if daily_water_override_lpcd else norm["domestic"]
        flushing_lpcd = norm["flushing"]
        total_lpcd = domestic_lpcd + flushing_lpcd

        daily_demand_liters = estimated_occupancy * total_lpcd
        annual_demand_kl = (daily_demand_liters * 365.0) / 1000.0

        # Rainwater Harvesting (RWH) Calculation
        # V = Area (sqm) * Rainfall (m) * Runoff_Coeff * Filter_Efficiency
        footprint_sqm = scenario.building_footprint_sqm or (scenario.gross_plot_area_sqm * scenario.ground_coverage_pct / 100.0)
        catchment_area_sqm = footprint_sqm * 0.90  # 90% usable catchment
        runoff_coeff = 0.85  # Concrete / paved roof runoff
        filter_efficiency = 0.80
        rainfall_m = annual_rainfall_mm / 1000.0

        rwh_potential_kl = catchment_area_sqm * rainfall_m * runoff_coeff * filter_efficiency
        rwh_compliance = bua_sqm >= 1000.0 or footprint_sqm >= 500.0  # Mandatory under UDCPR Rule 10.3

        # STP (Sewage Treatment Plant)
        # MPCB / MoEFCC Norm: Mandatory for BUA >= 20,000 sqm or wastewater >= 20 kL/day
        daily_wastewater_liters = daily_demand_liters * 0.80
        stp_required = (bua_sqm >= 20000.0) or (daily_wastewater_liters >= 20000.0)
        stp_capacity_kld = math.ceil((daily_wastewater_liters / 1000.0) * 1.15) if stp_required else 0.0

        # Treated water reuse for flushing and landscaping (up to flushing demand + 10%)
        flushing_demand_liters = estimated_occupancy * flushing_lpcd
        treated_reuse_liters = min(daily_wastewater_liters * 0.85, flushing_demand_liters * 1.10) if stp_required else 0.0
        net_freshwater_demand = max(0.0, daily_demand_liters - treated_reuse_liters)

        # Groundwater risk assessment
        gw_risk = "LOW"
        if net_freshwater_demand > 200000:
            gw_risk = "HIGH"
        elif net_freshwater_demand > 75000:
            gw_risk = "MODERATE"

        assumptions = [
            f"Occupancy based on {density} m²/capita density norm (Total ~{estimated_occupancy:,} persons).",
            f"Domestic demand {domestic_lpcd:.1f} LPCD, Flushing demand {flushing_lpcd:.1f} LPCD.",
            f"Pune average annual precipitation {annual_rainfall_mm:.0f} mm (IMD 1991–2020 normals).",
            f"Rooftop catchment runoff coefficient {runoff_coeff}, filter efficiency {filter_efficiency}.",
            f"STP treated effluent reused for dual-plumbing flushing and landscaping."
        ]

        rwh_offset_pct = round((rwh_potential_kl / annual_demand_kl) * 100.0, 1) if annual_demand_kl > 0 else 0.0

        return WaterSustainabilityProfile(
            estimated_occupancy=estimated_occupancy,
            daily_water_demand_liters=daily_demand_liters,
            domestic_water_demand_lpcd=domestic_lpcd,
            flushing_water_demand_lpcd=flushing_lpcd,
            annual_water_demand_kiloliters=round(annual_demand_kl, 2),
            annual_rainfall_mm=annual_rainfall_mm,
            roof_catchment_area_sqm=round(catchment_area_sqm, 2),
            runoff_coefficient=runoff_coeff,
            filtration_efficiency=filter_efficiency,
            annual_rainwater_harvesting_liters=round(rwh_potential_kl * 1000.0, 1),
            annual_rainwater_harvesting_kl=round(rwh_potential_kl, 2),
            rwh_offset_percentage=rwh_offset_pct,
            wastewater_generation_liters_day=round(daily_wastewater_liters, 1),
            stp_capacity_kld=stp_capacity_kld,
            treated_water_reuse_liters_day=round(treated_reuse_liters, 1),
            net_freshwater_demand_liters_day=round(net_freshwater_demand, 1),
            groundwater_dependency_risk=gw_risk,
            assumptions=assumptions
        )

    def calculate_energy_sustainability(
        self,
        scenario: DevelopmentScenario,
        solar_usable_roof_pct: float = 65.0
    ) -> EnergySustainabilityProfile:
        """
        Calculates baseline building energy demand, rooftop solar PV capacity,
        expected annual solar generation, and grid dependency.
        """
        typology = scenario.typology
        epi = self.epi_baselines.get(typology, 75.0)
        bua_sqm = scenario.total_built_up_area_sqm or (scenario.gross_plot_area_sqm * scenario.fsi_consumed)

        annual_demand_kwh = bua_sqm * epi
        monthly_demand_kwh = annual_demand_kwh / 12.0

        # Rooftop solar PV
        footprint_sqm = scenario.building_footprint_sqm or (scenario.gross_plot_area_sqm * scenario.ground_coverage_pct / 100.0)
        usable_solar_area_sqm = footprint_sqm * (solar_usable_roof_pct / 100.0)

        # Standard monocrystalline PV: ~8 sqm per kWp installed (including pathways/setbacks)
        installed_kwp = usable_solar_area_sqm / 8.0 if usable_solar_area_sqm > 0 else 0.0

        # Pune Solar yield: ~1550 kWh/kWp/year (GHI = 1900 kWh/m2, PR = 0.75, Eff = 20%)
        annual_solar_generation_kwh = installed_kwp * 1550.0

        if annual_demand_kwh > 0:
            offset_pct = min(100.0, (annual_solar_generation_kwh / annual_demand_kwh) * 100.0)
        else:
            offset_pct = 0.0

        grid_dependency_pct = max(0.0, 100.0 - offset_pct)
        annual_grid_kwh = max(0.0, annual_demand_kwh - annual_solar_generation_kwh)

        assumptions = [
            f"Baseline Energy Performance Index (EPI): {epi} kWh/m²/year for {typology.value}.",
            f"Usable solar rooftop fraction: {solar_usable_roof_pct}% of footprint (~{usable_solar_area_sqm:.1f} m²).",
            f"Array layout standard: 8.0 m² gross roof per kWp installed monocrystalline capacity.",
            f"Pune solar insolation: 1,900 kWh/m²/year, system PR 0.75 (~1,550 kWh/kWp/year yield).",
            f"Net-metering connection as per MERC Grid Interactive Solar PV Regulations 2020."
        ]

        return EnergySustainabilityProfile(
            energy_performance_index_kwh_sqm_year=epi,
            annual_building_energy_demand_kwh=round(annual_demand_kwh, 2),
            monthly_energy_demand_kwh=round(monthly_demand_kwh, 2),
            usable_rooftop_solar_area_sqm=round(usable_solar_area_sqm, 2),
            solar_panel_efficiency_pct=20.0,
            annual_solar_insolation_kwh_sqm=1900.0,
            system_performance_ratio=0.75,
            installed_solar_pv_capacity_kwp=round(installed_kwp, 2),
            annual_solar_pv_generation_kwh=round(annual_solar_generation_kwh, 2),
            renewable_energy_offset_pct=round(offset_pct, 2),
            grid_energy_dependency_pct=round(grid_dependency_pct, 2),
            annual_grid_electricity_kwh=round(annual_grid_kwh, 2),
            assumptions=assumptions
        )

    def calculate_greenspace_sustainability(
        self,
        scenario: DevelopmentScenario
    ) -> GreenSpaceEnvironmentalProfile:
        """
        Evaluates open space, UDCPR Rule 3.4.1 mandatory 10% RG compliance,
        permeable surface ratio, tree plantation count, and ecological buffers.
        """
        plot_sqm = scenario.gross_plot_area_sqm
        footprint_sqm = scenario.building_footprint_sqm or (plot_sqm * scenario.ground_coverage_pct / 100.0)
        open_space_sqm = max(0.0, plot_sqm - footprint_sqm)
        open_space_pct = (open_space_sqm / plot_sqm) * 100.0 if plot_sqm > 0 else 0.0

        # UDCPR Rule 3.4.1: Mandatory Recreational Open Space (RG) = 10% of plot area if plot >= 4000 sqm
        mandatory_rg_sqm = plot_sqm * 0.10 if plot_sqm >= 4000.0 else 0.0
        rg_compliance = open_space_sqm >= mandatory_rg_sqm

        # Permeable ground (lawns, pavers with grass joints) ~ 55% of open space
        permeable_sqm = open_space_sqm * 0.55
        green_cover_pct = (permeable_sqm / plot_sqm) * 100.0 if plot_sqm > 0 else 0.0

        # Tree count: 1 tree per 80 sqm of plot area (PMC / PCMC Tree Authority standard)
        tree_count = max(5, int(plot_sqm / 80.0))

        # Heat island mitigation score: based on green cover and open space
        heat_island_score = min(100.0, max(20.0, (open_space_pct * 0.6) + (green_cover_pct * 1.5) + 20.0))

        # Ecological constraints from scenario metadata
        ecological_constraints = []
        is_floodline = False
        is_hill = False

        constraints = scenario.site_constraints or []
        for c in constraints:
            c_lower = c.lower()
            if "flood" in c_lower or "blue line" in c_lower:
                is_floodline = True
                ecological_constraints.append("River Blue Floodline proximity constraint identified.")
            if "hill" in c_lower or "bdp" in c_lower or "biodiversity" in c_lower:
                is_hill = True
                ecological_constraints.append("Hill-top / Hill-slope BDP conservation zone restriction.")

        return GreenSpaceEnvironmentalProfile(
            gross_plot_area_sqm=plot_sqm,
            open_space_provided_sqm=round(open_space_sqm, 2),
            open_space_pct=round(open_space_pct, 2),
            mandatory_rg_required_sqm=round(mandatory_rg_sqm, 2),
            rg_compliance=rg_compliance,
            green_cover_pct=round(green_cover_pct, 2),
            permeable_ground_area_sqm=round(permeable_sqm, 2),
            tree_plantation_count=tree_count,
            heat_island_mitigation_score=round(heat_island_score, 1),
            floodline_proximity_meters=None if not is_floodline else 35.0,
            is_within_floodline_buffer=is_floodline,
            is_within_hill_slope_bdp=is_hill,
            ecological_constraints=ecological_constraints
        )

    def calculate_construction_sustainability(
        self,
        scenario: DevelopmentScenario,
        concrete_volume_cum: Optional[float] = None,
        rebar_steel_tonnes: Optional[float] = None
    ) -> ConstructionSustainabilityProfile:
        """
        Estimates material intensities, construction waste volume,
        and recycling targets.
        """
        bua_sqm = scenario.total_built_up_area_sqm or (scenario.gross_plot_area_sqm * scenario.fsi_consumed)

        # Standard structural coefficients if not provided from Phase 07.4
        c_volume = concrete_volume_cum if concrete_volume_cum else (bua_sqm * 0.40)
        s_tonnes = rebar_steel_tonnes if rebar_steel_tonnes else (bua_sqm * 0.045)
        aac_volume = bua_sqm * 0.12  # AAC blocks for masonry

        # Construction demolition waste (C&D Norms India: ~40 kg/sqm of new construction BUA)
        waste_tonnes = (bua_sqm * 42.0) / 1000.0

        assumptions = [
            f"Concrete structural intensity: ~0.40 m³/m² BUA (M30/M40 design mix).",
            f"Steel reinforcement intensity: ~45 kg/m² BUA (Fe550D TMT).",
            f"Masonry envelope: Autoclaved Aerated Concrete (AAC) blocks ~0.12 m³/m² BUA.",
            f"C&D waste generation benchmark: 42 kg/m² as per CPCB 2022 Guidelines.",
            f"80% on-site construction waste segregation target for GRIHA compliance."
        ]

        return ConstructionSustainabilityProfile(
            concrete_volume_cum=round(c_volume, 2),
            rebar_steel_tonnes=round(s_tonnes, 2),
            aac_blocks_cum=round(aac_volume, 2),
            estimated_construction_waste_tonnes=round(waste_tonnes, 2),
            waste_segregation_target_pct=80.0,
            recycled_aggregate_target_pct=15.0,
            regional_material_sourcing_pct=75.0,
            assumptions=assumptions
        )

    def evaluate_sustainability(
        self,
        scenario: DevelopmentScenario,
        daily_water_override_lpcd: Optional[float] = None,
        annual_rainfall_mm: float = 850.0,
        solar_usable_roof_pct: float = 65.0,
        concrete_volume_cum: Optional[float] = None,
        rebar_steel_tonnes: Optional[float] = None
    ) -> SustainabilityAssessmentResult:
        """
        Full integrated sustainability assessment for a development scenario.
        """
        water_prof = self.calculate_water_sustainability(scenario, daily_water_override_lpcd, annual_rainfall_mm)
        energy_prof = self.calculate_energy_sustainability(scenario, solar_usable_roof_pct)
        greenspace_prof = self.calculate_greenspace_sustainability(scenario)
        const_prof = self.calculate_construction_sustainability(scenario, concrete_volume_cum, rebar_steel_tonnes)

        # Composite score calculation (0 to 100)
        # Weights: Water (25%), Energy & Solar (30%), Green Space (25%), Construction Sustainability (20%)
        water_score = 50.0
        if water_prof.rainwater_harvesting_mandatory and water_prof.rainwater_harvesting_potential_kl > 500:
            water_score += 25.0
        if water_prof.stp_required and water_prof.treated_water_reuse_liters_day > 0:
            water_score += 25.0
        elif not water_prof.stp_required:
            water_score += 15.0

        energy_score = min(100.0, 40.0 + (energy_prof.renewable_energy_offset_pct * 3.0))

        green_score = greenspace_prof.heat_island_mitigation_score
        if not greenspace_prof.rg_compliance:
            green_score *= 0.60
        if greenspace_prof.is_within_floodline_buffer or greenspace_prof.is_within_hill_slope_bdp:
            green_score *= 0.50

        const_score = 65.0  # Base standard for AAC blocks and regional sourcing

        composite_score = round(
            (water_score * 0.25) +
            (energy_score * 0.30) +
            (green_score * 0.25) +
            (const_score * 0.20),
            1
        )
        composite_score = min(100.0, max(0.0, composite_score))

        # Indicative GRIHA Rating
        if composite_score >= 80.0:
            griha_rating = "GRIHA 5-Star (Exemplary Practice)"
        elif composite_score >= 68.0:
            griha_rating = "GRIHA 4-Star (High Efficiency)"
        elif composite_score >= 55.0:
            griha_rating = "GRIHA 3-Star (Standard Green)"
        elif composite_score >= 40.0:
            griha_rating = "GRIHA 2-Star (Basic Compliance)"
        else:
            griha_rating = "GRIHA 1-Star / Uncertified"

        disclaimers = [
            "This sustainability evaluation is indicative and intended solely for preliminary development feasibility planning.",
            "Certified green building ratings (GRIHA / IGBC / LEED) require detailed MEP engineering simulations and third-party audit.",
            "Water harvesting yields are weather-dependent and subject to monsoon seasonal distribution."
        ]

        return SustainabilityAssessmentResult(
            scenario_id=scenario.scenario_id,
            water_profile=water_prof,
            energy_profile=energy_prof,
            greenspace_profile=greenspace_prof,
            construction_profile=const_prof,
            composite_sustainability_score=composite_score,
            griha_indicative_rating=griha_rating,
            statutory_disclaimers=disclaimers
        )


_sustainability_engine_instance: Optional[SustainabilityEngine] = None

def get_sustainability_engine() -> SustainabilityEngine:
    global _sustainability_engine_instance
    if _sustainability_engine_instance is None:
        _sustainability_engine_instance = SustainabilityEngine()
    return _sustainability_engine_instance
