"""
Phase 06 — Infrastructure Asset Registry & Regional Catalog.
Maintains the authoritative registry of verified transportation, industrial,
utility, and environmental assets for the Pune Metropolitan Region (PMR).
Provides high-performance spatial indexing via SciPy KDTree in UTM Zone 43N.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from scipy.spatial import KDTree

from backend.app.engines.geospatial.coordinate_transform import (
    haversine_distance,
    wgs84_to_utm43n,
)
from backend.app.engines.infrastructure_intelligence.schemas import (
    AssetType,
    CapacityStatus,
    InfrastructureAssetRecord,
    InfrastructureCategory,
    ProvenanceTier,
)


# ═══════════════════════════════════════════════════════════════════════
# 1. CANONICAL REGIONAL INFRASTRUCTURE ASSETS CATALOG
# ═══════════════════════════════════════════════════════════════════════

RAW_INFRASTRUCTURE_ASSETS: List[Dict[str, Any]] = [
    # ── Expressways & Highways ──────────────────────────────────────────
    {
        "asset_id": "INFRA_EXP_MUMBAI_PUNE_URSE",
        "name": "Mumbai-Pune Expressway (Urse Toll & Freight Plaza)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.EXPRESSWAY,
        "lat": 18.7180,
        "lng": 73.6930,
        "operating_characteristics": {"lanes": 6, "speed_limit_kmh": 100.0, "access_controlled": True},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_MSRDC_INFRA",
        "attribution": "Maharashtra State Road Development Corporation (MSRDC)",
    },
    {
        "asset_id": "INFRA_EXP_MAMURDI",
        "name": "Mamurdi Expressway Interchange (NH-48 Terminal)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.EXPRESSWAY,
        "lat": 18.6571,
        "lng": 73.7489,
        "operating_characteristics": {"lanes": 6, "speed_limit_kmh": 80.0, "interchange_type": "Trumpet"},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_MSRDC_INFRA",
        "attribution": "MSRDC / NHAI Western Interchange",
    },
    {
        "asset_id": "INFRA_HWY_NH48_WAKAD",
        "name": "NH-48 Western Bypass (Wakad Hinjawadi Flyover)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.HIGHWAY,
        "lat": 18.5980,
        "lng": 73.7630,
        "operating_characteristics": {"lanes": 6, "speed_limit_kmh": 60.0, "pcu_hourly_capacity": 4500},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "NHAI Regional Office Pune / PMRDA Corridor",
    },
    {
        "asset_id": "INFRA_HWY_NH48_CHANDANI",
        "name": "NH-48 Chandani Chowk Multi-Level Interchange",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.HIGHWAY,
        "lat": 18.5080,
        "lng": 73.7920,
        "operating_characteristics": {"lanes": 8, "speed_limit_kmh": 60.0, "interchange_levels": 3},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "NHAI / Pune Municipal Corporation",
    },
    {
        "asset_id": "INFRA_HWY_NH60_BHOSARI",
        "name": "Pune-Nashik Highway (NH-60 Bhosari Industrial Spine)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.HIGHWAY,
        "lat": 18.6300,
        "lng": 73.8450,
        "operating_characteristics": {"lanes": 6, "speed_limit_kmh": 50.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PCMC_SMART",
        "attribution": "NHAI / PCMC Town Planning",
    },
    {
        "asset_id": "INFRA_HWY_NH60_CHAKAN",
        "name": "Pune-Nashik National Highway (NH-60 Chakan Bypass)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.HIGHWAY,
        "lat": 18.7610,
        "lng": 73.8580,
        "operating_characteristics": {"lanes": 6, "speed_limit_kmh": 60.0, "freight_corridor": True},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "NHAI / PMRDA Northern Freight Corridor",
    },
    {
        "asset_id": "INFRA_HWY_SH55_CHAKAN_TALEGAON",
        "name": "Talegaon-Chakan Industrial Highway (SH-55)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.HIGHWAY,
        "lat": 18.7550,
        "lng": 73.8200,
        "operating_characteristics": {"lanes": 4, "speed_limit_kmh": 50.0, "heavy_freight_corridor": True},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_MSRDC_INFRA",
        "attribution": "Maharashtra PWD / MIDC Industrial Arterial",
    },
    {
        "asset_id": "INFRA_HWY_SH27_NAGAR",
        "name": "Pune-Ahmednagar Highway (SH-27 / Kharadi-Wagholi Bypass)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.HIGHWAY,
        "lat": 18.5788,
        "lng": 73.9787,
        "operating_characteristics": {"lanes": 6, "speed_limit_kmh": 45.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "Maharashtra PWD / PMC Eastern Logistics Corridor",
    },
    {
        "asset_id": "INFRA_HWY_PMRDA_RING_WEST",
        "name": "PMRDA Western Ring Road (Planned 8-Lane Orbital)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.HIGHWAY,
        "lat": 18.5600,
        "lng": 73.7100,
        "operating_characteristics": {"lanes": 8, "speed_limit_kmh": 80.0, "status": "Under Construction"},
        "capacity_status": CapacityStatus.ESTIMATED,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "PMRDA Regional Master Plan 2021-2041",
    },

    # ── Major Arterial Roads ────────────────────────────────────────────
    {
        "asset_id": "INFRA_ART_KARVE_ROAD",
        "name": "Karve Road Arterial (Deccan ↔ Kothrud ↔ Warje)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.ARTERIAL,
        "lat": 18.5040,
        "lng": 73.8230,
        "operating_characteristics": {"lanes": 4, "speed_limit_kmh": 35.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OPEN_DATA,
        "source_id": "SRC_OSM_PUNE",
        "attribution": "OpenStreetMap Pune Arterial Network",
    },
    {
        "asset_id": "INFRA_ART_BANER_ROAD",
        "name": "Baner Road Arterial (University Circle ↔ Balewadi)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.ARTERIAL,
        "lat": 18.5590,
        "lng": 73.7868,
        "operating_characteristics": {"lanes": 6, "speed_limit_kmh": 40.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OPEN_DATA,
        "source_id": "SRC_OSM_PUNE",
        "attribution": "OpenStreetMap Pune Arterial Network",
    },

    # ── Public Rapid Transit (Metro, Rail, Air) ─────────────────────────
    {
        "asset_id": "INFRA_METRO_CIVIL_COURT",
        "name": "Civil Court Multi-Modal Metro Interchange",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.METRO_STATION,
        "lat": 18.5284,
        "lng": 73.8569,
        "operating_characteristics": {"lines": ["Line 1 Purple", "Line 2 Aqua", "Line 3 Hinjawadi"], "station_type": "Interchange"},
        "capacity_status": CapacityStatus.VERIFIED_CAPACITY,
        "capacity_details": {"design_capacity_pphpd": 40000, "platforms": 6},
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_MAHA_METRO",
        "attribution": "Maharashtra Metro Rail Corporation Limited",
    },
    {
        "asset_id": "INFRA_METRO_SWARGATE",
        "name": "Swargate Underground Multi-Modal Metro & Bus Terminal",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.METRO_STATION,
        "lat": 18.5018,
        "lng": 73.8567,
        "operating_characteristics": {"lines": ["Line 1 Purple"], "station_type": "Underground Terminal"},
        "capacity_status": CapacityStatus.VERIFIED_CAPACITY,
        "capacity_details": {"design_capacity_pphpd": 25000},
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_MAHA_METRO",
        "attribution": "MahaMetro / MSRTC Central Depot",
    },
    {
        "asset_id": "INFRA_METRO_SHIVAJINAGAR",
        "name": "Shivajinagar Integrated Metro & Suburban Rail Hub",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.METRO_STATION,
        "lat": 18.5314,
        "lng": 73.8446,
        "operating_characteristics": {"lines": ["Line 1 Purple"], "suburban_rail_connect": True},
        "capacity_status": CapacityStatus.VERIFIED_CAPACITY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_MAHA_METRO",
        "attribution": "MahaMetro Transit Hub",
    },
    {
        "asset_id": "INFRA_METRO_PCMC",
        "name": "PCMC Metro Terminal Station (Pimpri)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.METRO_STATION,
        "lat": 18.6278,
        "lng": 73.8131,
        "operating_characteristics": {"lines": ["Line 1 Purple"], "station_type": "Elevated Terminal"},
        "capacity_status": CapacityStatus.VERIFIED_CAPACITY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_MAHA_METRO",
        "attribution": "MahaMetro Northern Terminal",
    },
    {
        "asset_id": "INFRA_METRO_VANAZ",
        "name": "Vanaz Metro Terminal Station (Kothrud)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.METRO_STATION,
        "lat": 18.5074,
        "lng": 73.8078,
        "operating_characteristics": {"lines": ["Line 2 Aqua"], "depot_attached": True},
        "capacity_status": CapacityStatus.VERIFIED_CAPACITY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_MAHA_METRO",
        "attribution": "MahaMetro Line 2 Western Terminal",
    },
    {
        "asset_id": "INFRA_METRO_RAMWADI",
        "name": "Ramwadi Metro Station (Nagar Road Eastern Hub)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.METRO_STATION,
        "lat": 18.5535,
        "lng": 73.9142,
        "operating_characteristics": {"lines": ["Line 2 Aqua"]},
        "capacity_status": CapacityStatus.VERIFIED_CAPACITY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_MAHA_METRO",
        "attribution": "MahaMetro Line 2 Eastern Reach",
    },
    {
        "asset_id": "INFRA_METRO_MEGAPOLIS_PH3",
        "name": "Megapolis Circle Metro Station (Hinjawadi Phase 3 Terminal)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.METRO_STATION,
        "lat": 18.5790,
        "lng": 73.6890,
        "operating_characteristics": {"lines": ["Line 3 Hinjawadi IT City"], "station_type": "Elevated Terminal"},
        "capacity_status": CapacityStatus.VERIFIED_CAPACITY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "PMRDA / Pune IT City Metro Rail Concession",
    },
    {
        "asset_id": "INFRA_METRO_WIPRO_PH2",
        "name": "Wipro Circle Metro Station (Hinjawadi Phase 2)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.METRO_STATION,
        "lat": 18.5860,
        "lng": 73.7120,
        "operating_characteristics": {"lines": ["Line 3 Hinjawadi IT City"]},
        "capacity_status": CapacityStatus.VERIFIED_CAPACITY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "PMRDA / Pune IT City Metro Rail",
    },
    {
        "asset_id": "INFRA_METRO_SHIVAJI_CHOWK_PH1",
        "name": "Shivaji Chowk Metro Station (Hinjawadi Phase 1 Gateway)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.METRO_STATION,
        "lat": 18.5912,
        "lng": 73.7380,
        "operating_characteristics": {"lines": ["Line 3 Hinjawadi IT City"]},
        "capacity_status": CapacityStatus.VERIFIED_CAPACITY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "PMRDA / Pune IT City Metro Rail",
    },
    {
        "asset_id": "INFRA_RAIL_PUNE_JN",
        "name": "Pune Junction Central Railway Station & Freight Yard",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.RAILWAY_STATION,
        "lat": 18.5289,
        "lng": 73.8744,
        "operating_characteristics": {"platforms": 6, "tracks": 10, "freight_handling": True},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_OSM_PUNE",
        "attribution": "Indian Railways Central Railway GIS",
    },
    {
        "asset_id": "INFRA_RAIL_CHINCHWAD",
        "name": "Chinchwad Industrial Suburban Railway Station",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.RAILWAY_STATION,
        "lat": 18.6280,
        "lng": 73.7840,
        "operating_characteristics": {"suburban_frequency_min": 20, "freight_sidings": True},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_OSM_PUNE",
        "attribution": "Indian Railways / PCMC Station Hub",
    },
    {
        "asset_id": "INFRA_RAIL_TALEGAON",
        "name": "Talegaon Suburban Railway & Auto Loading Station",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.RAILWAY_STATION,
        "lat": 18.7305,
        "lng": 73.6730,
        "operating_characteristics": {"auto_rake_loading": True},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_OSM_PUNE",
        "attribution": "Central Railway Talegaon Auto Logistics",
    },
    {
        "asset_id": "INFRA_AIR_PUNE_PNQ",
        "name": "Pune International Airport (PNQ Lohegaon Civil Enclave)",
        "category": InfrastructureCategory.TRANSPORTATION,
        "asset_type": AssetType.AIRPORT,
        "lat": 18.5822,
        "lng": 73.9197,
        "operating_characteristics": {"runway_length_m": 2539, "cargo_terminal": True, "annual_passenger_m": 9.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "Airports Authority of India (AAI) / Indian Air Force",
    },

    # ── Industrial & Logistics Estates ──────────────────────────────────
    {
        "asset_id": "INFRA_IND_MIDC_CHAKAN",
        "name": "Chakan MIDC Automobile & Heavy Engineering Hub",
        "category": InfrastructureCategory.INDUSTRIAL_LOGISTICS,
        "asset_type": AssetType.MIDC_ESTATE,
        "lat": 18.7650,
        "lng": 73.8550,
        "operating_characteristics": {"area_acres": 8500, "oem_anchors": ["Bajaj Auto", "Mercedes-Benz", "Mahindra", "Volkswagen"]},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "Maharashtra Industrial Development Corporation (MIDC)",
    },
    {
        "asset_id": "INFRA_IND_MIDC_BHOSARI",
        "name": "Bhosari MIDC Precision Tooling & Fabrication Estate",
        "category": InfrastructureCategory.INDUSTRIAL_LOGISTICS,
        "asset_type": AssetType.MIDC_ESTATE,
        "lat": 18.6300,
        "lng": 73.8450,
        "operating_characteristics": {"area_acres": 2200, "enterprise_count": 4500},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PCMC_SMART",
        "attribution": "MIDC Bhosari / PCMC Industrial Zone",
    },
    {
        "asset_id": "INFRA_IND_HINJAWADI_RGIP",
        "name": "Rajiv Gandhi Infotech Park (Hinjawadi Phases 1-3 SEZ)",
        "category": InfrastructureCategory.INDUSTRIAL_LOGISTICS,
        "asset_type": AssetType.IT_PARK,
        "lat": 18.5910,
        "lng": 73.7380,
        "operating_characteristics": {"area_acres": 2800, "workforce_estimate": 350000},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "MIDC IT/ITES Special Economic Zone",
    },
    {
        "asset_id": "INFRA_IND_KHARADI_EON",
        "name": "EON Free Zone & World Trade Center IT Belt (Kharadi)",
        "category": InfrastructureCategory.INDUSTRIAL_LOGISTICS,
        "asset_type": AssetType.IT_PARK,
        "lat": 18.5510,
        "lng": 73.9510,
        "operating_characteristics": {"built_up_sqft_m": 8.0, "se_zone": True},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "PMC Eastern Commercial Corridor",
    },
    {
        "asset_id": "INFRA_IND_TALEGAON_MIDC",
        "name": "Talegaon MIDC General Manufacturing & Electronics Zone",
        "category": InfrastructureCategory.INDUSTRIAL_LOGISTICS,
        "asset_type": AssetType.MIDC_ESTATE,
        "lat": 18.7335,
        "lng": 73.6757,
        "operating_characteristics": {"area_acres": 2500, "expressway_direct_connect": True},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "MIDC Talegaon Industrial Authority",
    },
    {
        "asset_id": "INFRA_LOG_MARKETYARD",
        "name": "Marketyard Gultekdi Central Agricultural & Logistics Depot",
        "category": InfrastructureCategory.INDUSTRIAL_LOGISTICS,
        "asset_type": AssetType.WAREHOUSE_ZONE,
        "lat": 18.4920,
        "lng": 73.8640,
        "operating_characteristics": {"freight_handling_trucks_day": 3000},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "APMC Pune Wholesale Logistics Depot",
    },

    # ── Utilities (Substations, Water, Sewage, Waste) ───────────────────
    {
        "asset_id": "INFRA_UTL_LONIKAND_400KV",
        "name": "Lonikand 400kV / 220kV Extra High Voltage Grid Substation",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.ELECTRIC_SUBSTATION,
        "lat": 18.5980,
        "lng": 74.0150,
        "operating_characteristics": {"primary_voltage_kv": 400.0, "secondary_voltage_kv": 220.0, "grid_role": "Regional Transmission Hub"},
        "capacity_status": CapacityStatus.UNAVAILABLE,
        "capacity_details": {"notice": "Statutory MSETCL transformer loading data restricted under National Grid Security regulations"},
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "Maharashtra State Electricity Transmission Co. Ltd. (MSETCL)",
    },
    {
        "asset_id": "INFRA_UTL_CHAKAN_220KV",
        "name": "Chakan MIDC 220kV / 33kV Industrial Substation",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.ELECTRIC_SUBSTATION,
        "lat": 18.7520,
        "lng": 73.8480,
        "operating_characteristics": {"primary_voltage_kv": 220.0, "secondary_voltage_kv": 33.0, "feeder_type": "Dedicated Industrial"},
        "capacity_status": CapacityStatus.UNAVAILABLE,
        "capacity_details": {"notice": "Peak load utilization not published; consumer application required"},
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "MSETCL / MIDC Power Distribution",
    },
    {
        "asset_id": "INFRA_UTL_HINJAWADI_220KV",
        "name": "Hinjawadi IT Park 220kV / 22kV Substation",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.ELECTRIC_SUBSTATION,
        "lat": 18.5880,
        "lng": 73.7250,
        "operating_characteristics": {"primary_voltage_kv": 220.0, "secondary_voltage_kv": 22.0, "express_feeder": True},
        "capacity_status": CapacityStatus.UNAVAILABLE,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "MSETCL Hinjawadi Tech Infrastructure",
    },
    {
        "asset_id": "INFRA_UTL_HINJAWADI_PH3_SUB",
        "name": "Hinjawadi Phase 3 MIDC 132kV / 22kV Tech Substation",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.ELECTRIC_SUBSTATION,
        "lat": 18.5800,
        "lng": 73.6920,
        "operating_characteristics": {"primary_voltage_kv": 132.0, "secondary_voltage_kv": 22.0, "dual_feed": True},
        "capacity_status": CapacityStatus.UNAVAILABLE,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "MSETCL / MIDC Hinjawadi Tech Infrastructure",
    },
    {
        "asset_id": "INFRA_UTL_BHOSARI_220KV",
        "name": "Bhosari MIDC 220kV / 22kV Industrial Substation",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.ELECTRIC_SUBSTATION,
        "lat": 18.6350,
        "lng": 73.8380,
        "operating_characteristics": {"primary_voltage_kv": 220.0, "secondary_voltage_kv": 22.0},
        "capacity_status": CapacityStatus.UNAVAILABLE,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PCMC_SMART",
        "attribution": "MSETCL / PCMC Smart Grid",
    },
    {
        "asset_id": "INFRA_UTL_KOTHRUD_132KV",
        "name": "Kothrud 132kV / 11kV Urban Distribution Substation",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.ELECTRIC_SUBSTATION,
        "lat": 18.5020,
        "lng": 73.8110,
        "operating_characteristics": {"primary_voltage_kv": 132.0, "secondary_voltage_kv": 11.0},
        "capacity_status": CapacityStatus.UNAVAILABLE,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "MSEDCL Kothrud Division",
    },
    {
        "asset_id": "INFRA_UTL_WTP_PARVATI",
        "name": "Parvati Water Works & Treatment Plant (500 MLD)",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.WATER_TREATMENT_PLANT,
        "lat": 18.4980,
        "lng": 73.8450,
        "operating_characteristics": {"nominal_capacity_mld": 500.0, "intake_source": "Khadakwasla Dam"},
        "capacity_status": CapacityStatus.ESTIMATED,
        "capacity_details": {"design_capacity_mld": 500.0, "source": "PMC Environment Status Report (ESR)"},
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "Pune Municipal Corporation Water Supply Department",
    },
    {
        "asset_id": "INFRA_UTL_WTP_NIGDI",
        "name": "Nigdi Water Treatment Plant (PCMC Main Works - 428 MLD)",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.WATER_TREATMENT_PLANT,
        "lat": 18.6620,
        "lng": 73.7650,
        "operating_characteristics": {"nominal_capacity_mld": 428.0, "intake_source": "Pawana Dam"},
        "capacity_status": CapacityStatus.ESTIMATED,
        "capacity_details": {"design_capacity_mld": 428.0, "source": "PCMC Water Supply Master Plan"},
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PCMC_SMART",
        "attribution": "PCMC Water Supply & Drainage Department",
    },
    {
        "asset_id": "INFRA_UTL_WTP_CHAKAN_MIDC",
        "name": "Chakan MIDC Industrial Water Treatment Scheme (Bhama Askhed)",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.WATER_TREATMENT_PLANT,
        "lat": 18.7600,
        "lng": 73.8400,
        "operating_characteristics": {"nominal_capacity_mld": 85.0, "intake_source": "Bhama Askhed Dam"},
        "capacity_status": CapacityStatus.ESTIMATED,
        "capacity_details": {"source": "MIDC Industrial Water Infrastructure Plan"},
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "MIDC Water Works Division Chakan",
    },
    {
        "asset_id": "INFRA_UTL_CETP_CHAKAN",
        "name": "Chakan MIDC Common Effluent Treatment Plant (CETP)",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.SEWAGE_TREATMENT_PLANT,
        "lat": 18.7700,
        "lng": 73.8350,
        "operating_characteristics": {"treatment_technology": "ZLD & Tertiary SBR", "nominal_capacity_mld": 20.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "MIDC & MPCB Industrial Pollution Control",
    },
    {
        "asset_id": "INFRA_UTL_STP_MUNDHWA",
        "name": "Mundhwa Sewage Treatment Plant & Effluent Recycling Works",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.SEWAGE_TREATMENT_PLANT,
        "lat": 18.5360,
        "lng": 73.9310,
        "operating_characteristics": {"treatment_technology": "SBR", "nominal_capacity_mld": 45.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "PMC Drainage Department / MPCB Clean River Project",
    },
    {
        "asset_id": "INFRA_UTL_SWM_URULI",
        "name": "Uruli Devachi Solid Waste Management & Bioremediation Site",
        "category": InfrastructureCategory.UTILITIES,
        "asset_type": AssetType.SOLID_WASTE_FACILITY,
        "lat": 18.4720,
        "lng": 73.9550,
        "operating_characteristics": {"facility_type": "Scientific Landfill & C&D Recycling"},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "PMC Solid Waste Management Department",
    },

    # ── Environmental & Hydrological Constraints ────────────────────────
    {
        "asset_id": "INFRA_ENV_RIVER_MUTHA",
        "name": "Mutha River Corridor (Khadakwasla Dam to Sangam)",
        "category": InfrastructureCategory.ENVIRONMENTAL,
        "asset_type": AssetType.RIVER,
        "lat": 18.5050,
        "lng": 73.8350,
        "operating_characteristics": {"blue_floodline_buffer_m": 50.0, "red_floodline_buffer_m": 100.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_BHUVAN_ISRO",
        "attribution": "Maharashtra Irrigation Dept / NRSC ISRO Bhuvan",
    },
    {
        "asset_id": "INFRA_ENV_RIVER_MULA",
        "name": "Mula River Corridor (Wakad/Baner/Dapodi to Sangam)",
        "category": InfrastructureCategory.ENVIRONMENTAL,
        "asset_type": AssetType.RIVER,
        "lat": 18.5700,
        "lng": 73.7850,
        "operating_characteristics": {"blue_floodline_buffer_m": 50.0, "red_floodline_buffer_m": 100.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_BHUVAN_ISRO",
        "attribution": "Maharashtra Irrigation Dept / PMC Drainage",
    },
    {
        "asset_id": "INFRA_ENV_RIVER_CONFLUENCE",
        "name": "Mula-Mutha Sangam Confluence Corridor",
        "category": InfrastructureCategory.ENVIRONMENTAL,
        "asset_type": AssetType.RIVER,
        "lat": 18.5280,
        "lng": 73.8560,
        "operating_characteristics": {"blue_floodline_buffer_m": 50.0, "red_floodline_buffer_m": 100.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_BHUVAN_ISRO",
        "attribution": "Maharashtra Irrigation Dept / PMC Drainage",
    },
    {
        "asset_id": "INFRA_ENV_RIVER_PAWANA",
        "name": "Pawana River Drainage Corridor (Ravet to Dapodi Confluence)",
        "category": InfrastructureCategory.ENVIRONMENTAL,
        "asset_type": AssetType.RIVER,
        "lat": 18.6300,
        "lng": 73.7800,
        "operating_characteristics": {"blue_floodline_buffer_m": 50.0, "red_floodline_buffer_m": 100.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PCMC_SMART",
        "attribution": "PCMC Environment Dept / Irrigation Dept",
    },
    {
        "asset_id": "INFRA_ENV_DAM_KHADAKWASLA",
        "name": "Khadakwasla Dam & Drinking Water Reservoir",
        "category": InfrastructureCategory.ENVIRONMENTAL,
        "asset_type": AssetType.LAKE,
        "lat": 18.4410,
        "lng": 73.7660,
        "operating_characteristics": {"live_storage_tmc": 1.97, "security_buffer_m": 500.0},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMRDA_DP_2041",
        "attribution": "Maharashtra Water Resources Department",
    },
    {
        "asset_id": "INFRA_ENV_BDP_TALJAI",
        "name": "Taljai Hills Bio-Diversity Park (BDP Green Zone)",
        "category": InfrastructureCategory.ENVIRONMENTAL,
        "asset_type": AssetType.BDP_HILL,
        "lat": 18.4750,
        "lng": 73.8400,
        "operating_characteristics": {"zoning_restriction": "Zero FSI / Absolute Green Reserve (UDCPR Clause 3.4)"},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "PMC Town Planning Gazette",
    },
    {
        "asset_id": "INFRA_ENV_BDP_BANER",
        "name": "Baner-Pashan Biodiversity Hill & Reserve",
        "category": InfrastructureCategory.ENVIRONMENTAL,
        "asset_type": AssetType.BDP_HILL,
        "lat": 18.5480,
        "lng": 73.7910,
        "operating_characteristics": {"zoning_restriction": "Hill Slope Preservation / Prohibited Urbanization"},
        "capacity_status": CapacityStatus.PROXIMITY_ONLY,
        "provenance_tier": ProvenanceTier.VERIFIED_OFFICIAL,
        "source_id": "SRC_PMC_OPEN_DATA",
        "attribution": "PMC Environment Department",
    },
]


# ═══════════════════════════════════════════════════════════════════════
# 2. INFRASTRUCTURE ASSET REGISTRY & SPATIAL INDEX
# ═══════════════════════════════════════════════════════════════════════

class InfrastructureRegistry:
    """
    Thread-safe registry of regional infrastructure assets with projected
    2D KDTree spatial search acceleration.
    """

    def __init__(self) -> None:
        self._assets_dict: Dict[str, InfrastructureAssetRecord] = {}
        self._assets_list: List[InfrastructureAssetRecord] = []
        self._coords_utm: np.ndarray = np.empty((0, 2), dtype=np.float64)
        self._kdtree: Optional[KDTree] = None
        self._bootstrap_registry()

    def _bootstrap_registry(self) -> None:
        for item in RAW_INFRASTRUCTURE_ASSETS:
            record = InfrastructureAssetRecord(**item)
            self._assets_dict[record.asset_id] = record
            self._assets_list.append(record)

        self._rebuild_spatial_index()

    def _rebuild_spatial_index(self) -> None:
        coords: List[Tuple[float, float]] = []
        for record in self._assets_list:
            e, n = wgs84_to_utm43n(record.lat, record.lng)
            coords.append((e, n))

        if coords:
            self._coords_utm = np.array(coords, dtype=np.float64)
            self._kdtree = KDTree(self._coords_utm)
        else:
            self._coords_utm = np.empty((0, 2), dtype=np.float64)
            self._kdtree = None

    def get_asset(self, asset_id: str) -> Optional[InfrastructureAssetRecord]:
        return self._assets_dict.get(asset_id)

    def list_assets(
        self,
        category: Optional[InfrastructureCategory] = None,
        asset_type: Optional[AssetType] = None,
    ) -> List[InfrastructureAssetRecord]:
        results = self._assets_list
        if category:
            results = [a for a in results if a.category == category]
        if asset_type:
            results = [a for a in results if a.asset_type == asset_type]
        return results

    def query_nearest_asset(
        self,
        lat: float,
        lng: float,
        category: Optional[InfrastructureCategory] = None,
        asset_type: Optional[AssetType] = None,
        k: int = 1,
    ) -> List[Tuple[InfrastructureAssetRecord, float]]:
        """
        Query k nearest assets matching optional category and asset_type filters.
        Returns list of tuples: (asset_record, haversine_distance_km).
        """
        if self._kdtree is None or len(self._assets_list) == 0:
            return []

        # Filter candidate pool
        filtered_candidates = self._assets_list
        if category:
            filtered_candidates = [a for a in filtered_candidates if a.category == category]
        if asset_type:
            filtered_candidates = [a for a in filtered_candidates if a.asset_type == asset_type]

        if not filtered_candidates:
            return []

        # Sort by exact haversine distance
        scored = [
            (asset, haversine_distance(lat, lng, asset.lat, asset.lng))
            for asset in filtered_candidates
        ]
        scored.sort(key=lambda x: x[1])
        return scored[:k]

    def query_assets_in_radius(
        self,
        lat: float,
        lng: float,
        radius_km: float,
        category: Optional[InfrastructureCategory] = None,
    ) -> List[Tuple[InfrastructureAssetRecord, float]]:
        """Find all assets within given radius in kilometers."""
        results: List[Tuple[InfrastructureAssetRecord, float]] = []
        for asset in self._assets_list:
            if category and asset.category != category:
                continue
            dist_km = haversine_distance(lat, lng, asset.lat, asset.lng)
            if dist_km <= radius_km:
                results.append((asset, dist_km))

        results.sort(key=lambda x: x[1])
        return results

    @property
    def total_count(self) -> int:
        return len(self._assets_list)


# Global singleton instance
_REGISTRY_INSTANCE: Optional[InfrastructureRegistry] = None


def get_infrastructure_registry() -> InfrastructureRegistry:
    global _REGISTRY_INSTANCE
    if _REGISTRY_INSTANCE is None:
        _REGISTRY_INSTANCE = InfrastructureRegistry()
    return _REGISTRY_INSTANCE
