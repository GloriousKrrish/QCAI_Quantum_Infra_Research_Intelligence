# PHASE 05.9 — DATA SOURCE REGISTER
## Canonical Data Source Catalog for Pune Metropolitan Region (PMR)

---

## 1. PURPOSE AND SCOPE

The **Data Source Register** serves as the authoritative, tamper-evident index of all official, statutory, and verified open data sources integrated into **QUANTUM ESTATE X**.

In strict accordance with the project's scientific and legal principles:
1. **No Synthetic Fabrication**: No fictitious government bodies, fake survey numbers, or simulated cadastral boundaries may be designated as statutory records.
2. **Mandatory Licensing Attribution**: Every data ingest must record the legal license, terms of use, and copyright attribution statement.
3. **Usage Constraints Transparency**: Known limitations (e.g. non-surveyed road widths, unverified crowdsourced tags, outdated satellite epochs) must be explicitly disclosed to analytical engines and decision-makers.

---

## 2. SUMMARY OF CANONICAL DATA SOURCES

The table below catalogs the 10 canonical regional data sources configured in [`source_registry.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/source_registry.py):

| Source ID | Publisher / Authority | Dataset Title | Provenance Tier | License | Category | Refresh Cycle |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `SRC_PMRDA_DP_2041` | Pune Metropolitan Region Dev. Authority | Draft Development Plan 2041 & Regional Envelopes | `VERIFIED_OFFICIAL` | Statutory Master Plan (MRTP Act 1966) | Administrative / Planning | Static / Triennial |
| `SRC_MAHA_METRO` | Maharashtra Metro Rail Corp. Ltd | Pune Metro Phase 1 & 2 Station & Alignment Survey | `VERIFIED_OFFICIAL` | Public Transit Master Plan | Transportation | Quarterly |
| `SRC_PMC_OPEN_DATA` | Pune Municipal Corporation (PMC) | PMC Civic Amenities, Wards & Municipal Limits | `VERIFIED_OFFICIAL` | National Open Data License (GODL-India) | Civic / Administrative | Semi-Annual |
| `SRC_PCMC_SMART` | Pimpri Chinchwad Smart City Ltd | PCMC Smart City Infrastructure & Sensor Points | `VERIFIED_OFFICIAL` | GODL-India | Infrastructure | Monthly |
| `SRC_MAHA_RERA` | Maharashtra Real Estate Regulatory Authority | Registered Real Estate Projects & Promoter Filings | `VERIFIED_OFFICIAL` | Real Estate (Regulation & Dev.) Act 2016 | Real Estate Registry | Weekly |
| `SRC_MAHA_BHOOMI` | Mahabhumi / Land Records Dept. Maharashtra | Cadastral Village Boundaries & Gat Maps | `VERIFIED_OFFICIAL` | Maharashtra Land Revenue Code 1966 | Cadastral / Land | Ad-hoc / On-Demand |
| `SRC_MSRDC_INFRA` | Maharashtra State Road Dev. Corp. | Pune Ring Road & Arterial Highway Alignments | `VERIFIED_OFFICIAL` | Statutory Infrastructure Right-of-Way | Transportation | Milestone-Based |
| `SRC_OSM_PUNE` | OpenStreetMap Foundation & Contributors | PMR Transport, Buildings, Healthcare & Transit | `VERIFIED_OPEN_DATA` | Open Data Commons ODbL 1.0 | Multi-Domain | Daily / Continuous |
| `SRC_BHUVAN_ISRO` | NRSC / ISRO Bhuvan Geoportal | PMR Land Use / Land Cover (LULC) & Water Bodies | `VERIFIED_OFFICIAL` | ISRO Data Dissemination Policy | Environmental / GIS | Annual |
| `SRC_CPCB_ENVIS` | Central & State Pollution Control Board | PMR Continuous Ambient Air & River Quality Mon. | `VERIFIED_OFFICIAL` | CPCB Environmental Public Domain | Environmental | Real-Time / Daily |

---

## 3. DETAILED SOURCE SPECIFICATIONS

### 3.1. `SRC_PMRDA_DP_2041` — PMRDA Draft Development Plan 2041
- **Publisher**: Pune Metropolitan Region Development Authority (PMRDA), Government of Maharashtra.
- **Statutory Authority**: Maharashtra Regional and Town Planning Act, 1966 (MRTP Act).
- **Primary URL**: `https://pmrda.gov.in/`
- **Data Category**: `ADMINISTRATIVE` / `PLANNING`
- **Provenance Tier**: `VERIFIED_OFFICIAL`
- **Coordinate Reference System**: EPSG:4326 (WGS-84) / EPSG:32643 (UTM 43N).
- **Geographic Envelope**: PMRDA jurisdiction ($7,256\text{ km}^2$, 9 talukas, 814 villages).
- **Attribution Statement**: *"Pune Metropolitan Region Development Authority (PMRDA), Govt of Maharashtra (Government Statutory Master Plan (MRTP Act 1966))"*
- **Licensing & Usage Terms**: Published for statutory public feedback and regional planning governance under the MRTP Act 1966. Commercial resale of raw spatial boundaries is prohibited; derived spatial suitability analysis is permitted.
- **Known Limitations & Constraints**:
  - The DP 2041 has undergone public objections and hearings; statutory modifications (Arbitration / High Court directives) may amend specific village reservation parcels.
  - Development boundaries must be verified against the physical revenue office gazette.

---

### 3.2. `SRC_MAHA_METRO` — MahaMetro Pune Phase 1 & 2 Transit Alignments
- **Publisher**: Maharashtra Metro Rail Corporation Limited (MahaMetro), Joint Venture of Govt of India and Govt of Maharashtra.
- **Primary URL**: `https://www.punemetrorail.org/`
- **Data Category**: `TRANSPORTATION`
- **Provenance Tier**: `VERIFIED_OFFICIAL`
- **Coordinate Reference System**: EPSG:4326 (Surveyed Geodetic GPS coordinates).
- **Ingested Features**: Operational transit interchanges (Civil Court, Pune Station, Shivajinagar, Swargate, Vanaz, Ramwadi, PCMC, Nal Stop).
- **Attribution Statement**: *"Maharashtra Metro Rail Corporation Limited (MahaMetro) (Public Transit Master Infrastructure Plan)"*
- **Licensing & Usage Terms**: Public domain infrastructure layout published for passenger navigation, multi-modal integration, and transit-oriented development (TOD).
- **Known Limitations & Constraints**:
  - Underground station centroid coordinates represent concourse/surface entrances; subsurface tunnel depths and tunnel easements require dedicated geotechnical drawings.
  - Phase 2 extension routes (e.g. Swargate to Katraj, Vanaz to Chandani Chowk) remain subject to final Central Cabinet sanction.

---

### 3.3. `SRC_PMC_OPEN_DATA` — Pune Municipal Corporation Open Data Portal
- **Publisher**: Pune Municipal Corporation (PMC).
- **Primary URL**: `https://opendata.punecorporation.org/`
- **Data Category**: `INFRASTRUCTURE` / `CIVIC`
- **Provenance Tier**: `VERIFIED_OFFICIAL`
- **Licensing**: Government Open Data License - India (GODL-India).
- **Coverage**: Pune Municipal City limits ($516\text{ km}^2$, following 23 merged villages expansion).
- **Attribution Statement**: *"Pune Municipal Corporation Open Data Portal (Government Open Data License - India)"*
- **Known Limitations & Constraints**:
  - Attribute freshness varies across ward offices; water supply pipeline and solid waste collection routes are updated on divergent administrative schedules.
  - Boundary accuracy at the fringe merged villages requires harmonization with PMRDA outer zoning.

---

### 3.4. `SRC_PCMC_SMART` — Pimpri-Chinchwad Smart City Infrastructure
- **Publisher**: Pimpri Chinchwad Smart City Limited (PCSCL) & PCMC.
- **Primary URL**: `https://www.pcmcindia.gov.in/`
- **Data Category**: `INFRASTRUCTURE` / `UTILITIES`
- **Provenance Tier**: `VERIFIED_OFFICIAL`
- **Licensing**: Government Open Data License - India (GODL-India).
- **Coverage**: PCMC municipal envelope ($181\text{ km}^2$, industrial zones of Bhosari, Nigdi, Pimpri, Chikhali).
- **Attribution Statement**: *"Pimpri Chinchwad Smart City Limited & PCMC (GODL-India)"*
- **Known Limitations & Constraints**:
  - Industrial corridor utility lines (high-tension electrical, piped gas) may contain safety buffer exclusion zones not visible on open smart city layers.

---

### 3.5. `SRC_MAHA_RERA` — Maharashtra Real Estate Regulatory Authority
- **Publisher**: Maharashtra Real Estate Regulatory Authority (MahaRERA).
- **Primary URL**: `https://maharera.mahaonline.gov.in/`
- **Data Category**: `REAL_ESTATE`
- **Provenance Tier**: `VERIFIED_OFFICIAL`
- **Licensing**: Statutory Public Registry under Section 4 and Section 34 of the Real Estate (Regulation and Development) Act, 2016.
- **Coverage**: All registered residential and commercial projects across Maharashtra.
- **Attribution Statement**: *"Maharashtra Real Estate Regulatory Authority (MahaRERA Public Registry, RERA Act 2016)"*
- **Known Limitations & Constraints**:
  - Project completion dates reflect statutory disclosures filed by promoters; on-ground physical construction velocity requires independent satellite or site audit.
  - Unregistered or completed pre-2017 legacy projects do not appear in this register.

---

### 3.6. `SRC_MAHA_BHOOMI` — Mahabhumi Land Records & Mahabhunaksha
- **Publisher**: Revenue and Forest Department, Government of Maharashtra (Settlement Commissioner and Director of Land Records).
- **Primary URL**: `https://mahabhunaksha.mahabhumi.gov.in/`
- **Data Category**: `CADASTRAL` / `LAND_RECORDS`
- **Provenance Tier**: `VERIFIED_OFFICIAL`
- **Licensing**: Maharashtra Land Revenue Code, 1966.
- **Coverage**: Village cadastral maps, Gat numbers, 7/12 (Saat-Baara) extracts.
- **Attribution Statement**: *"Mahabhumi Land Records Dept, Govt of Maharashtra (Maharashtra Land Revenue Code 1966)"*
- **Known Limitations & Constraints**:
  - Exact boundary lines require formal measurement (*Mojani*) by the Taluka Inspector of Land Records (TILR). Electronic Gat maps are informative and cannot replace an on-site demarcation certificate.
  - Pending litigations or private encumbrances on 7/12 extracts must be verified via physical sub-registrar title searches.

---

### 3.7. `SRC_MSRDC_INFRA` — MSRDC Ring Road & Highway Alignments
- **Publisher**: Maharashtra State Road Development Corporation (MSRDC).
- **Primary URL**: `https://msrdc.in/`
- **Data Category**: `TRANSPORTATION` / `HIGHWAYS`
- **Provenance Tier**: `VERIFIED_OFFICIAL`
- **Licensing**: Statutory Right-of-Way Public Dissemination.
- **Coverage**: Pune Ring Road (East and West phases: $173.7\text{ km}$, 8-lane expressway corridor).
- **Attribution Statement**: *"Maharashtra State Road Development Corporation (MSRDC Ring Road Corridor Infrastructure Plan)"*
- **Known Limitations & Constraints**:
  - Land acquisition in specific packages is ongoing; centerline alignment shifts of $\pm 50\text{ meters}$ can occur prior to physical notification under Section 3D of the NHAI/MSRDC Act.

---

### 3.8. `SRC_OSM_PUNE` — OpenStreetMap Pune Metropolitan Area
- **Publisher**: OpenStreetMap Foundation (OSMF) and Global Mapping Community.
- **Primary URL**: `https://www.openstreetmap.org/`
- **Data Category**: `MULTI_DOMAIN` (Buildings, Highways, Amenities, POIs)
- **Provenance Tier**: `VERIFIED_OPEN_DATA`
- **Licensing**: Open Data Commons Open Database License 1.0 (ODbL 1.0).
- **Coverage**: Pune Metropolitan Region road network, IT park building footprints (Hinjewadi, Magarpatta, Kharadi, Chakan), civic points of interest.
- **Attribution Statement**: *"© OpenStreetMap contributors (ODbL 1.0, https://www.openstreetmap.org/copyright)"*
- **Known Limitations & Constraints**:
  - Crowdsourced geometry: road widths and speed limits are partially modeled using IRC-106 defaults when explicit tags (`lanes`, `maxspeed`) are missing.
  - Building levels are frequently estimated as $3.2\text{ meters}$ per level where LiDAR or surveyed height attributes are absent.

---

### 3.9. `SRC_BHUVAN_ISRO` — NRSC / ISRO Bhuvan Geoportal
- **Publisher**: National Remote Sensing Centre (NRSC), Indian Space Research Organisation (ISRO).
- **Primary URL**: `https://bhuvan.nrsc.gov.in/`
- **Data Category**: `ENVIRONMENTAL` / `HYDROLOGY`
- **Provenance Tier**: `VERIFIED_OFFICIAL`
- **Licensing**: ISRO / DOS Open Data Dissemination Policy.
- **Coverage**: 1:50,000 Land Use / Land Cover (LULC), Mula-Mutha river drainage networks, flood line hazard zones.
- **Attribution Statement**: *"National Remote Sensing Centre (NRSC), ISRO Bhuvan Platform"*
- **Known Limitations & Constraints**:
  - Satellite revisits and classified classifications are updated on an annual or triennial basis; rapid urban encroachment post-classification may not be captured immediately.

---

### 3.10. `SRC_CPCB_ENVIS` — CPCB / MPCB Ambient Environmental Monitoring
- **Publisher**: Central Pollution Control Board (CPCB) & Maharashtra Pollution Control Board (MPCB).
- **Primary URL**: `https://cpcb.nic.in/`
- **Data Category**: `ENVIRONMENTAL`
- **Provenance Tier**: `VERIFIED_OFFICIAL`
- **Licensing**: National Environmental Monitoring Public Domain.
- **Coverage**: Continuous Ambient Air Quality Monitoring Stations (CAAQMS) at Shivaji Nagar, Katraj, Hadapsar, Bhosari, Lohegaon.
- **Attribution Statement**: *"Central Pollution Control Board & Maharashtra Pollution Control Board (National Air Quality Index System)"*
- **Known Limitations & Constraints**:
  - Spatial coverage is point-source based; regional pollution contour maps require spatial kriging or dispersion modeling, which carries interpolation uncertainty.

---

## 4. COMPLIANCE & LEGAL INGESTION AUDIT

To preserve strict compliance with Indian copyright, intellectual property, and geospatial data guidelines (Ministry of Science & Technology National Geospatial Policy 2022):
1. **Attribution Inheritance**: Every spatial feature stored in the `spatial_features` table stores its origin `source_id` as a foreign key referencing the `sources` table.
2. **Export Watermarking**: GeoJSON and Shapefile exports automatically include the mandatory attribution strings in their feature headers.
3. **No Web-Scraping of Restricted Portals**: The system prohibits unauthorized scraping of captchas, gated credential systems, or bot-protected portals, relying solely on open data APIs, statutory public gazettes, and authorized user uploads.
