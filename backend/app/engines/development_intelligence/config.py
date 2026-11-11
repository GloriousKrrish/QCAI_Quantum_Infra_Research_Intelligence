"""
Phase 07.1 — Development & Engineering Intelligence Engine Configuration.
Statutory standards, authority classifications, and engineering conversion constants.
"""

from __future__ import annotations

from typing import Dict, List

# ═══════════════════════════════════════════════════════════════════════
# 1. ENGINEERING & GEOMETRIC CONSTANTS
# ═══════════════════════════════════════════════════════════════════════

SQFT_PER_ACRE: float = 43560.0
SQFT_PER_SQM: float = 10.7639104
SQM_PER_HECTARE: float = 10000.0
ACRES_PER_HECTARE: float = 2.47105

# ═══════════════════════════════════════════════════════════════════════
# 2. STATUTORY AUTHORITIES & REGULATORY CODES
# ═══════════════════════════════════════════════════════════════════════

STATUTORY_REFERENCES: Dict[str, Dict[str, str]] = {
    "UDCPR_2020": {
        "title": "Unified Development Control and Promotion Regulations for Maharashtra State (UDCPR 2020)",
        "gazette_date": "2020-12-02",
        "authority": "Urban Development Department, Government of Maharashtra",
        "act": "Maharashtra Regional and Town Planning Act, 1966 (MRTP Act 1966)",
        "applicable_scope": "All Municipal Corporations, Municipal Councils, and Development Authorities in Maharashtra (excluding Mumbai Corporation, MMRDA, and specific Navi Mumbai nodes)",
    },
    "PMC_DP_2041": {
        "title": "Pune Municipal Corporation Development Plan 2021-2041",
        "gazette_date": "2021-06-30",
        "authority": "Pune Municipal Corporation (PMC)",
        "act": "MRTP Act 1966 Section 31",
        "applicable_scope": "Core Pune City and 34 Merged Peripheral Villages (516 km²)",
    },
    "PCMC_DP": {
        "title": "Pimpri-Chinchwad Municipal Corporation Sanctioned Development Plan",
        "gazette_date": "2018-09-15",
        "authority": "Pimpri-Chinchwad Municipal Corporation (PCMC)",
        "act": "MRTP Act 1966",
        "applicable_scope": "PCMC Urban Limits (181 km²)",
    },
    "PMRDA_REGIONAL_DP": {
        "title": "PMRDA Draft Regional Development Plan 2021-2041",
        "gazette_date": "2021-08-02",
        "authority": "Pune Metropolitan Region Development Authority (PMRDA)",
        "act": "Maharashtra Act No. III of 2015",
        "applicable_scope": "PMRDA Metropolitan Envelope outside PMC/PCMC municipal limits (7,256 km²)",
    },
    "MIDC_REGULATIONS": {
        "title": "Maharashtra Industrial Development Corporation (MIDC) Development Control Rules",
        "gazette_date": "2019-04-01",
        "authority": "Maharashtra Industrial Development Corporation (MIDC)",
        "act": "MID Act 1961",
        "applicable_scope": "Designated MIDC Industrial Belts (Chakan, Bhosari, Talegaon, Ranjangaon, Hinjawadi)",
    },
    "NBC_2016": {
        "title": "National Building Code of India 2016 (SP 7: 2016)",
        "gazette_date": "2016-12-01",
        "authority": "Bureau of Indian Standards (BIS)",
        "act": "National Standards Framework",
        "applicable_scope": "Structural design, fire & life safety (Part 4), building services (Part 8), and parking norms (Part 3)",
    },
}

# ═══════════════════════════════════════════════════════════════════════
# 3. ROAD WIDTH CLASSIFICATIONS (UDCPR 2020 TABLE 6-A)
# ═══════════════════════════════════════════════════════════════════════

ROAD_WIDTH_TIERS: List[Dict[str, object]] = [
    {"tier_id": "LESS_THAN_9M", "min_m": 0.0, "max_m": 8.99, "label": "Narrow Lane (< 9.0m)"},
    {"tier_id": "9M_TO_12M", "min_m": 9.0, "max_m": 11.99, "label": "Sub-Arterial (9.0m - 12.0m)"},
    {"tier_id": "12M_TO_15M", "min_m": 12.0, "max_m": 14.99, "label": "Collector Road (12.0m - 15.0m)"},
    {"tier_id": "15M_TO_18M", "min_m": 15.0, "max_m": 17.99, "label": "Secondary Arterial (15.0m - 18.0m)"},
    {"tier_id": "18M_TO_24M", "min_m": 18.0, "max_m": 23.99, "label": "Primary Arterial (18.0m - 24.0m)"},
    {"tier_id": "24M_TO_30M", "min_m": 24.0, "max_m": 29.99, "label": "Major Corridor (24.0m - 30.0m)"},
    {"tier_id": "30M_AND_ABOVE", "min_m": 30.0, "max_m": 120.0, "label": "Expressway / High-Density Transit (> 30.0m)"},
]

# ═══════════════════════════════════════════════════════════════════════
# 4. DEFAULT CONSERVATIVE FALLBACKS (WHEN INPUTS UNVERIFIED)
# ═══════════════════════════════════════════════════════════════════════

DEFAULT_CONSERVATIVE_ROAD_WIDTH_M: float = 9.0
DEFAULT_ASSUMED_SOIL_SBC_KN_M2: float = 200.0  # Medium dense soil; strictly requires borehole testing
PREMIUM_FSI_ASR_RATE_PCT: float = 35.0         # Premium FSI charged at 35% of Annual Statement of Rates (ASR)
MANDATORY_RG_OPEN_SPACE_PCT: float = 10.0      # Mandatory 10% Recreational Ground for plots > 0.4 ha (1 acre)
MANDATORY_AMENITY_SPACE_PCT: float = 5.0       # Amenity space reservation for plots > 1.0 ha

