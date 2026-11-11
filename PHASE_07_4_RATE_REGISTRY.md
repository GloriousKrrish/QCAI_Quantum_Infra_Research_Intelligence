# QUANTUM ESTATE X — PHASE 07.4 RATE REGISTRY
# Construction Unit Rates, Reference Schedules & Assumptions Database
## Regional Applicability: Pune Metropolitan Region (PMR), Maharashtra

---

## 1. Registry Architecture & Governance

The `CostRateRegistry` is a centralized database containing baseline construction unit rates with full lineage documentation. Every registered rate record tracks:
- Rate ID & Item Description
- Cost Component Category
- Unit of Measurement
- Baseline Rate Value (in INR)
- Geographic Applicability (PMR)
- Source Organization & Reference Document
- Effective Date & Provenance Tier
- Confidence Score (0.00 to 1.00)
- GST Tax Treatment

---

## 2. Standard Baseline Unit Rates (Q4-2026 Reference)

| Rate ID | Item Description | Category | Unit | Rate (₹) | Source Reference | Provenance Tier |
|---------|------------------|----------|------|----------|------------------|-----------------|
| `rate_site_prep_01` | Site Clearance, Demarcation & Peg Staking | `SITE_PREPARATION` | $m^2$ | ₹85 | Maharashtra PWD SSR Item 1.04 | `OFFICIAL_PWD_SSR` |
| `rate_excavation_01` | Bulk Basalt Rock Excavation | `EXCAVATION_EARTHWORK` | $m^3$ | ₹240 | PWD SSR 2024-2026 Item 2.12 | `OFFICIAL_PWD_SSR` |
| `rate_foundation_01` | Substructure Raft / Isolated Footing Concrete | `FOUNDATION_SUBSTRUCTURE` | $m^3$ | ₹5,800 | PWD SSR Item 4.15 (M25 RCC) | `OFFICIAL_PWD_SSR` |
| `rate_superstructure_01` | RCC Columns, Beams & Slab Superstructure | `RCC_SUPERSTRUCTURE` | $m^3$ | ₹6,450 | PWD SSR Item 5.02 (M30/M35) | `OFFICIAL_PWD_SSR` |
| `rate_steel_01` | TMT Reinforcement Steel Fe-550D | `STRUCTURAL_STEEL_REINFORCEMENT` | MT | ₹68,500 | JLL / CREDAI Pune Index Q4-2026 | `MARKET_BENCHMARK` |
| `rate_masonry_01` | AAC Block Masonry (150mm / 200mm) | `MASONRY_BLOCKWORK` | $m^2$ | ₹950 | PWD SSR Item 6.22 | `OFFICIAL_PWD_SSR` |
| `rate_roofing_01` | Terrace Slab Insulation & Parapet Walls | `ROOFING_AND_PARAPET` | $m^2$ | ₹680 | PWD SSR Item 7.08 | `OFFICIAL_PWD_SSR` |
| `rate_waterproofing_01` | Membrane & Chemical Waterproofing | `WATERPROOFING` | $m^2$ | ₹420 | PWD SSR Item 8.11 | `OFFICIAL_PWD_SSR` |
| `rate_doors_windows_01` | UPVC / Powder Coated Aluminum Windows | `DOORS_AND_WINDOWS` | $m^2$ | ₹3,400 | Market Survey Pune 2026 | `MARKET_BENCHMARK` |
| `rate_flooring_01` | Vitrified Tile Flooring (800x800mm) | `FLOORING_AND_TILING` | $m^2$ | ₹1,150 | PWD SSR Item 11.05 | `OFFICIAL_PWD_SSR` |
| `rate_paint_01` | Gypsum Plaster + Acrylic Emulsion Paint | `PLASTERING_AND_PAINTING` | $m^2$ | ₹380 | PWD SSR Item 12.18 | `OFFICIAL_PWD_SSR` |
| `rate_electrical_01` | Internal Electrical Wiring, DBs & Lighting | `ELECTRICAL_SYSTEMS` | $m^2$ | ₹1,250 | CPWD Electrical Schedule 2024 | `CPWD_SCHEDULE` |
| `rate_plumbing_01` | Internal & Shaft CPVC/UPVC Plumbing & Fixtures | `PLUMBING_AND_SANITARY` | $m^2$ | ₹880 | CPWD Sanitary Schedule 2024 | `CPWD_SCHEDULE` |
| `rate_hvac_01` | Ventilation & Provision for VRF / Split AC | `HVAC_SYSTEMS` | $m^2$ | ₹750 | ISHRAE Pune Commercial Index | `MARKET_BENCHMARK` |
| `rate_fire_01` | Hydrants, Sprinklers & Wet Riser System | `FIRE_FIGHTING_SAFETY` | $m^2$ | ₹480 | Maharashtra Fire Prevention Act | `OFFICIAL_PWD_SSR` |
| `rate_lifts_01` | Gearless Passenger Elevators (8-13 Passenger) | `LIFTS_VERTICAL_TRANSPORT` | unit | ₹18,00,000 | Otis / Schindler OEM Pune Q4-2026 | `MARKET_BENCHMARK` |
| `rate_infra_roads_01` | Internal Concrete Pavers, Curbs & Lighting | `EXTERNAL_DEVELOPMENT` | $m^2$ | ₹1,200 | PMC Infrastructure Norms 2026 | `OFFICIAL_PWD_SSR` |
| `rate_landscaping_01` | Garden Lawn, Trees, Shrubs & Drip Irrigation | `LANDSCAPING_HORTICULTURE` | $m^2$ | ₹550 | PMRDA RG Development Norms | `MARKET_BENCHMARK` |
| `rate_utilities_01` | STP, Transformer Yard & DG Backup Enclosure | `SITE_UTILITIES_INFRA` | lump | ₹35,00,000 | PMR Industrial / Comm Benchmark | `MARKET_BENCHMARK` |
| `rate_contingency_01` | Unforeseen Site & Subsurface Contingency | `CONTINGENCY_ALLOWANCE` | pct | 5.0% | CREDAI-MCHI Risk Standard | `MARKET_BENCHMARK` |

---

## 3. User Overrides & Audit Lineage

Users can override any unit rate through the REST API endpoint:
`POST /api/development/cost/rates`
Or via the frontend **Rate Registry Explorer** modal.

When an override occurs:
1. `provenance_tier` is automatically set to `USER_OVERRIDE`.
2. The `effective_date` is updated to the current UTC timestamp.
3. Subsequent cost estimation runs capture the overridden rate in the cryptographic SHA-256 `provenance_hash`.

