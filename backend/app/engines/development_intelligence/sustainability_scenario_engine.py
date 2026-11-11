"""
QUANTUM ESTATE X — DEVELOPMENT INTELLIGENCE ENGINE (PHASE 07.6)
Sustainability Scenario Engine
Generates 6 strategic green development variants with Capex premiums,
annual OpEx operational savings, and simple payback periods.
"""

from typing import List, Dict, Any, Optional
from .schemas import (
    DevelopmentScenario,
    SustainabilityAssessmentResult,
    SustainabilityScenarioVariant
)


class SustainabilityScenarioEngine:
    """
    Evaluates alternative sustainable intervention packages and their cost/carbon trade-offs.
    """

    def generate_sustainability_scenarios(
        self,
        scenario: DevelopmentScenario,
        baseline_sustainability: SustainabilityAssessmentResult,
        estimated_capex_crore: float = 25.0
    ) -> List[SustainabilityScenarioVariant]:
        """
        Synthesizes 6 strategic sustainability scenarios.
        """
        bua_sqm = scenario.total_built_up_area_sqm or (scenario.gross_plot_area_sqm * scenario.fsi_consumed)
        scale_factor = max(0.5, bua_sqm / 10000.0)

        # Baseline metrics from assessment
        base_water = baseline_sustainability.water_profile.annual_water_demand_kl
        base_rwh = baseline_sustainability.water_profile.rainwater_harvesting_potential_kl
        base_solar_gen = baseline_sustainability.energy_profile.annual_solar_pv_generation_kwh
        base_offset_pct = baseline_sustainability.energy_profile.renewable_energy_offset_pct
        base_greenspace = baseline_sustainability.greenspace_profile.open_space_provided_sqm
        base_score = baseline_sustainability.composite_sustainability_score

        scenarios: List[SustainabilityScenarioVariant] = []

        # 1. CONVENTIONAL BASELINE
        scenarios.append(
            SustainabilityScenarioVariant(
                variant_id="VAR-CONVENTIONAL",
                name="Conventional Standard Baseline",
                description="Statutory baseline compliance (NBC 2016 & UDCPR), standard fixtures, standard grid reliance.",
                water_demand_reduction_pct=0.0,
                rainwater_harvesting_kl=round(base_rwh, 1),
                solar_pv_generation_kwh=round(base_solar_gen, 1),
                grid_energy_offset_pct=round(base_offset_pct, 1),
                carbon_reduction_pct=0.0,
                green_space_sqm=round(base_greenspace, 1),
                additional_capex_crore=0.0,
                annual_opex_savings_crore=0.0,
                simple_payback_years=0.0,
                composite_sustainability_score=round(base_score, 1)
            )
        )

        # 2. WATER-EFFICIENT STRATEGY
        # Low flow aerators, sensor taps, dual flush, advanced MBR STP, injection borewell RWH
        water_capex = round(0.25 * scale_factor, 2)
        water_opex_saving = round(0.08 * scale_factor, 2)  # Water tanker avoidance & pumping power savings
        water_payback = round(water_capex / water_opex_saving, 1) if water_opex_saving > 0 else 3.2
        water_score = min(100.0, base_score + 14.0)

        scenarios.append(
            SustainabilityScenarioVariant(
                variant_id="VAR-WATER-EFFICIENT",
                name="Water-Secure & Closed-Loop Recycling",
                description="Ultra-low-flow aerated fixtures (6 LPM), dual-plumbing, Membrane Bioreactor (MBR) STP, and deep aquifer recharge pits.",
                water_demand_reduction_pct=28.0,
                rainwater_harvesting_kl=round(base_rwh * 1.25, 1),
                solar_pv_generation_kwh=round(base_solar_gen, 1),
                grid_energy_offset_pct=round(base_offset_pct, 1),
                carbon_reduction_pct=6.5,
                green_space_sqm=round(base_greenspace, 1),
                additional_capex_crore=water_capex,
                annual_opex_savings_crore=water_opex_saving,
                simple_payback_years=water_payback,
                composite_sustainability_score=round(water_score, 1)
            )
        )

        # 3. SOLAR-INTEGRATED STRATEGY
        # High efficiency TOPCon solar PV modules (22% eff), 80% roof coverage, solar water heaters
        solar_capex = round(0.55 * scale_factor, 2)
        solar_gen_enhanced = base_solar_gen * 1.45
        solar_opex_saving = round((solar_gen_enhanced * 8.5) / 10000000.0, 2)  # MSEDCL commercial/res tariff ~8.5 INR/kWh
        if solar_opex_saving <= 0:
            solar_opex_saving = round(0.12 * scale_factor, 2)
        solar_payback = round(solar_capex / solar_opex_saving, 1) if solar_opex_saving > 0 else 4.5
        solar_score = min(100.0, base_score + 18.0)

        scenarios.append(
            SustainabilityScenarioVariant(
                variant_id="VAR-SOLAR-INTEGRATED",
                name="Maximum Solar PV & Clean Energy",
                description="High-efficiency TOPCon solar PV modules on 80% rooftop, centralized solar heat pumps, and bidirectional smart net-metering.",
                water_demand_reduction_pct=0.0,
                rainwater_harvesting_kl=round(base_rwh, 1),
                solar_pv_generation_kwh=round(solar_gen_enhanced, 1),
                grid_energy_offset_pct=min(100.0, round(base_offset_pct * 1.45, 1)),
                carbon_reduction_pct=19.5,
                green_space_sqm=round(base_greenspace, 1),
                additional_capex_crore=solar_capex,
                annual_opex_savings_crore=solar_opex_saving,
                simple_payback_years=solar_payback,
                composite_sustainability_score=round(solar_score, 1)
            )
        )

        # 4. GREEN-SPACE-ENHANCED
        # Native tree plantation, permeable grass pavers, green roofs, cool roof high-SRI coating
        green_capex = round(0.20 * scale_factor, 2)
        green_opex_saving = round(0.04 * scale_factor, 2)  # Reduced HVAC heat load
        green_payback = round(green_capex / green_opex_saving, 1) if green_opex_saving > 0 else 5.0
        green_score = min(100.0, base_score + 12.0)

        scenarios.append(
            SustainabilityScenarioVariant(
                variant_id="VAR-GREEN-SPACE",
                name="Biophilic & Urban Heat Island Mitigation",
                description="Permeable grass paver driveways, native micro-forest (Miyawaki method), intensive green podium, and high-SRI cool roof coating.",
                water_demand_reduction_pct=5.0,
                rainwater_harvesting_kl=round(base_rwh, 1),
                solar_pv_generation_kwh=round(base_solar_gen, 1),
                grid_energy_offset_pct=round(base_offset_pct, 1),
                carbon_reduction_pct=4.0,
                green_space_sqm=round(base_greenspace * 1.30, 1),
                additional_capex_crore=green_capex,
                annual_opex_savings_crore=green_opex_saving,
                simple_payback_years=green_payback,
                composite_sustainability_score=round(green_score, 1)
            )
        )

        # 5. RESOURCE-EFFICIENT & LOW-CARBON MATERIALS
        # Fly-ash & GGBS blended cement (40% replacement), recycled steel, certified timber
        mat_capex = round(0.18 * scale_factor, 2)
        mat_opex_saving = round(0.02 * scale_factor, 2)
        mat_payback = round(mat_capex / mat_opex_saving, 1) if mat_opex_saving > 0 else 7.5
        mat_score = min(100.0, base_score + 10.0)

        scenarios.append(
            SustainabilityScenarioVariant(
                variant_id="VAR-RESOURCE-EFFICIENT",
                name="Low-Carbon Embodied Material Engineering",
                description="40% GGBS / fly-ash cement substitution, secondary electric-arc-furnace steel, regional aggregate sourcing (<50km), and zero-waste construction protocols.",
                water_demand_reduction_pct=0.0,
                rainwater_harvesting_kl=round(base_rwh, 1),
                solar_pv_generation_kwh=round(base_solar_gen, 1),
                grid_energy_offset_pct=round(base_offset_pct, 1),
                carbon_reduction_pct=21.0,
                green_space_sqm=round(base_greenspace, 1),
                additional_capex_crore=mat_capex,
                annual_opex_savings_crore=mat_opex_saving,
                simple_payback_years=mat_payback,
                composite_sustainability_score=round(mat_score, 1)
            )
        )

        # 6. COMBINED HIGH-PERFORMANCE SUSTAINABLE (GRIHA 5-Star Target)
        comb_capex = round((water_capex + solar_capex + green_capex + mat_capex) * 0.85, 2)  # Integrated MEP synergy discount
        comb_opex_saving = round((water_opex_saving + solar_opex_saving + green_opex_saving + mat_opex_saving) * 1.10, 2)
        comb_payback = round(comb_capex / comb_opex_saving, 1) if comb_opex_saving > 0 else 3.8
        comb_score = min(96.0, base_score + 36.0)

        scenarios.append(
            SustainabilityScenarioVariant(
                variant_id="VAR-COMBINED-SUSTAINABLE",
                name="GRIHA 5-Star Integrated High Performance",
                description="Comprehensive synergy of closed-loop water recycling, optimized solar PV, biophilic heat mitigation, and low-carbon cement chemistry.",
                water_demand_reduction_pct=32.0,
                rainwater_harvesting_kl=round(base_rwh * 1.30, 1),
                solar_pv_generation_kwh=round(solar_gen_enhanced, 1),
                grid_energy_offset_pct=min(100.0, round(base_offset_pct * 1.50, 1)),
                carbon_reduction_pct=38.5,
                green_space_sqm=round(base_greenspace * 1.30, 1),
                additional_capex_crore=comb_capex,
                annual_opex_savings_crore=comb_opex_saving,
                simple_payback_years=comb_payback,
                composite_sustainability_score=round(comb_score, 1)
            )
        )

        return scenarios


_sustainability_scenario_engine_instance: Optional[SustainabilityScenarioEngine] = None

def get_sustainability_scenario_engine() -> SustainabilityScenarioEngine:
    global _sustainability_scenario_engine_instance
    if _sustainability_scenario_engine_instance is None:
        _sustainability_scenario_engine_instance = SustainabilityScenarioEngine()
    return _sustainability_scenario_engine_instance

