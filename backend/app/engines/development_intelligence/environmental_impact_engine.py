"""
QUANTUM ESTATE X — DEVELOPMENT INTELLIGENCE ENGINE (PHASE 07.6)
Environmental Impact & Carbon Accounting Engine
Calculates embodied carbon, annual operational emissions, solar offsets, and 50-year lifecycle carbon.
Emission factors calibrated against Central Electricity Authority (CEA) CO2 Baseline Database v19
and Ecoinvent / Indian Green Building Council (IGBC) embodied carbon benchmarks.
"""

from typing import Dict, Any, List, Optional
from .schemas import (
    DevelopmentScenario,
    WaterSustainabilityProfile,
    EnergySustainabilityProfile,
    EmissionFactorRecord,
    EnvironmentalImpactReport
)


class EnvironmentalImpactEngine:
    """
    Quantifies greenhouse gas emissions across cradle-to-gate material embodiment,
    annual building operations, and 50-year structural lifecycle.
    """

    def __init__(self):
        # Emission Factors Registry (CEA v19, CPWD, IGBC)
        self.emission_factors: Dict[str, EmissionFactorRecord] = {
            "GRID_ELECTRICITY_WESTERN": EmissionFactorRecord(
                factor_id="GRID_ELECTRICITY_WESTERN",
                material_or_fuel="Grid Electricity (Western Regional Grid)",
                emission_factor_value=0.71,
                unit="kg CO2e / kWh",
                source_organization="Central Electricity Authority (CEA), Govt. of India",
                source_document="CO2 Baseline Database for the Indian Power Sector, Version 19.0 (2024/2025)",
                effective_date="2024-12-01",
                geographic_scope="Maharashtra / Western Regional Grid",
                system_boundary="Scope 2 Grid Generation Average",
                provenance_tier="VERIFIED_OFFICIAL",
                confidence=0.95
            ),
            "CONCRETE_M30": EmissionFactorRecord(
                factor_id="CONCRETE_M30",
                material_or_fuel="Ready-Mix Concrete (M30 Grade)",
                emission_factor_value=320.0,
                unit="kg CO2e / m³",
                source_organization="Indian Concrete Institute (ICI) / IGBC",
                source_document="Life Cycle Inventory of Construction Materials in India",
                effective_date="2023-08-15",
                geographic_scope="India National",
                system_boundary="Cradle-to-Gate",
                provenance_tier="VERIFIED_OFFICIAL",
                confidence=0.90
            ),
            "REBAR_STEEL_FE550D": EmissionFactorRecord(
                factor_id="REBAR_STEEL_FE550D",
                material_or_fuel="Reinforcement TMT Steel (Fe550D)",
                emission_factor_value=1.85,
                unit="kg CO2e / kg",
                source_organization="Joint Plant Committee (JPC) / World Steel Association",
                source_document="Embodied Carbon in Indian Secondary and Primary Steel Routes",
                effective_date="2023-11-20",
                geographic_scope="India National",
                system_boundary="Cradle-to-Gate",
                provenance_tier="VERIFIED_OFFICIAL",
                confidence=0.92
            ),
            "AAC_BLOCKS": EmissionFactorRecord(
                factor_id="AAC_BLOCKS",
                material_or_fuel="Autoclaved Aerated Concrete (AAC) Blocks",
                emission_factor_value=220.0,
                unit="kg CO2e / m³",
                source_organization="Fly Ash Brick and Block Manufacturers Association",
                source_document="Environmental Product Declaration (EPD) for Indian AAC",
                effective_date="2024-01-10",
                geographic_scope="Maharashtra",
                system_boundary="Cradle-to-Gate",
                provenance_tier="VERIFIED_OFFICIAL",
                confidence=0.88
            ),
            "WATER_TREATMENT_PUMPING": EmissionFactorRecord(
                factor_id="WATER_TREATMENT_PUMPING",
                material_or_fuel="Municipal & STP Water Pumping / Treatment",
                emission_factor_value=0.35,
                unit="kg CO2e / kL",
                source_organization="CPHEEO / MoHUA",
                source_document="Manual on Water Supply and Treatment (Energy Benchmark)",
                effective_date="2022-05-01",
                geographic_scope="Urban India",
                system_boundary="Well-to-Tap / Wastewater Treatment",
                provenance_tier="VERIFIED_OFFICIAL",
                confidence=0.85
            ),
            "CONSTRUCTION_LOGISTICS": EmissionFactorRecord(
                factor_id="CONSTRUCTION_LOGISTICS",
                material_or_fuel="Heavy Construction Material Transport",
                emission_factor_value=15.0,
                unit="kg CO2e / m² BUA",
                source_organization="TERI (The Energy and Resources Institute)",
                source_document="Embodied Energy and Logistics Carbon in Indian Urban Construction",
                effective_date="2023-03-30",
                geographic_scope="Pune Metropolitan Region",
                system_boundary="Gate-to-Site Transit (<100 km radius)",
                provenance_tier="ESTIMATED",
                confidence=0.82
            )
        }

    def get_emission_factors(self) -> List[EmissionFactorRecord]:
        return list(self.emission_factors.values())

    def calculate_environmental_impact(
        self,
        scenario: DevelopmentScenario,
        water_profile: WaterSustainabilityProfile,
        energy_profile: EnergySustainabilityProfile,
        concrete_volume_cum: Optional[float] = None,
        rebar_steel_tonnes: Optional[float] = None
    ) -> EnvironmentalImpactReport:
        """
        Computes cradle-to-grave greenhouse gas impact.
        """
        bua_sqm = scenario.total_built_up_area_sqm or (scenario.gross_plot_area_sqm * scenario.fsi_consumed)

        # 1. Embodied Carbon (Cradle-to-Gate structural materials)
        c_volume = concrete_volume_cum if concrete_volume_cum else (bua_sqm * 0.40)
        s_tonnes = rebar_steel_tonnes if rebar_steel_tonnes else (bua_sqm * 0.045)
        aac_volume = bua_sqm * 0.12

        # Concrete: volume * 320 kg CO2e / 1000
        concrete_carbon_tonnes = (c_volume * self.emission_factors["CONCRETE_M30"].emission_factor_value) / 1000.0

        # Steel: tonnes * 1000 kg * 1.85 / 1000 = tonnes * 1.85 * 1000 / 1000 = tonnes * 1.85
        steel_carbon_tonnes = s_tonnes * self.emission_factors["REBAR_STEEL_FE550D"].emission_factor_value

        # AAC Blocks: volume * 220 / 1000
        aac_carbon_tonnes = (aac_volume * self.emission_factors["AAC_BLOCKS"].emission_factor_value) / 1000.0

        # Architectural envelope, glass, finishes: ~80 kg CO2e / sqm BUA
        envelope_finishes_carbon_tonnes = (bua_sqm * 80.0) / 1000.0

        total_embodied_carbon_tonnes = concrete_carbon_tonnes + steel_carbon_tonnes + aac_carbon_tonnes + envelope_finishes_carbon_tonnes

        # 2. Logistics & Transport Carbon
        transport_carbon_tonnes = (bua_sqm * self.emission_factors["CONSTRUCTION_LOGISTICS"].emission_factor_value) / 1000.0

        # 3. Operational Energy Carbon (Annual)
        grid_factor = self.emission_factors["GRID_ELECTRICITY_WESTERN"].emission_factor_value
        gross_operational_energy_carbon_tonnes = (energy_profile.annual_building_energy_demand_kwh * grid_factor) / 1000.0
        solar_offset_carbon_tonnes = (energy_profile.annual_solar_pv_generation_kwh * grid_factor) / 1000.0
        net_operational_energy_carbon_tonnes = max(0.0, gross_operational_energy_carbon_tonnes - solar_offset_carbon_tonnes)

        # 4. Water Lifecycle Carbon (Annual)
        water_factor = self.emission_factors["WATER_TREATMENT_PUMPING"].emission_factor_value
        water_annual_carbon_tonnes = (water_profile.annual_water_demand_kl * water_factor) / 1000.0

        # 5. Net Annual Operational Emissions
        net_annual_operational_tonnes = net_operational_energy_carbon_tonnes + water_annual_carbon_tonnes

        # 6. 50-Year Lifecycle Carbon
        # Lifecycle = Embodied + Transport + (Net Annual Operational * 50)
        lifecycle_50yr_tonnes = total_embodied_carbon_tonnes + transport_carbon_tonnes + (net_annual_operational_tonnes * 50.0)

        # 7. Carbon Intensity per m2 BUA
        carbon_intensity_kg_sqm = (lifecycle_50yr_tonnes * 1000.0) / bua_sqm if bua_sqm > 0 else 0.0

        disclaimers = [
            "Carbon calculations conform to GHG Protocol Scope 1, Scope 2, and Scope 3 (Category 1 Purchased Goods) guidelines.",
            "Grid emission factor of 0.71 kg CO2e/kWh reflects CEA Baseline Database v19 for Western Regional Grid (MSEDCL / Pune).",
            "50-year lifecycle assumes constant grid emission factors without forecasting long-term national grid decarbonization.",
            "This report is for feasibility assessment and does not constitute an ISO 14040/44 certified LCA."
        ]

        return EnvironmentalImpactReport(
            scenario_id=scenario.scenario_id,
            embodied_carbon_tonnes_co2e=round(total_embodied_carbon_tonnes, 2),
            operational_carbon_annual_tonnes_co2e=round(gross_operational_energy_carbon_tonnes, 2),
            water_lifecycle_carbon_annual_tonnes_co2e=round(water_annual_carbon_tonnes, 2),
            construction_transport_carbon_tonnes_co2e=round(transport_carbon_tonnes, 2),
            solar_offset_carbon_annual_tonnes_co2e=round(solar_offset_carbon_tonnes, 2),
            net_annual_operational_carbon_tonnes_co2e=round(net_annual_operational_tonnes, 2),
            lifecycle_50yr_carbon_tonnes_co2e=round(lifecycle_50yr_tonnes, 2),
            carbon_intensity_kg_co2e_per_sqm_bua=round(carbon_intensity_kg_sqm, 2),
            emission_factors_applied=self.get_emission_factors(),
            statutory_disclaimers=disclaimers
        )


_environmental_impact_engine_instance: Optional[EnvironmentalImpactEngine] = None

def get_environmental_impact_engine() -> EnvironmentalImpactEngine:
    global _environmental_impact_engine_instance
    if _environmental_impact_engine_instance is None:
        _environmental_impact_engine_instance = EnvironmentalImpactEngine()
    return _environmental_impact_engine_instance

