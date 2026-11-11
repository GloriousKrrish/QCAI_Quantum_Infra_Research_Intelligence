# QUANTUM ESTATE X
## PHASE 07.3 — SCENARIO GENERATION & CAPACITY METHODOLOGY
### Analytical Synthesis, Statutory Deductions, and Indicative Metrics

---

## 1. Scenario Generation Pipeline

The scenario generation pipeline executes deterministic, mathematical decomposition of an analyzed parcel into viable, multi-block development schemes:

```
[Target Parcel Spatial Data]
         │
         ├── Gross Area (Acres / m²)
         ├── Coordinate Centroid & Cadastral Boundary
         ├── Abutting Road Width (m)
         └── Master Plan Zone (R1/R2/C1/C2/I1/I2)
         │
         ▼
[Development Regulatory Engine (Phase 07.1)]
         │
         ├── Statutory Deductions (Amenity 5%, Widening)
         ├── Net Developable Area (m²)
         ├── Base FSI + Premium FSI + TDR Capacity
         ├── Setback Matrix (Front, Rear, Side)
         └── Max Height Limit & Aviation / Defence Overlays
         │
         ▼
[Typology Parameter Engine]
         │
         ├── Floor-to-Floor Height (f2f)
         ├── Target Ground Coverage %
         ├── Efficiency Ratio & Floor Plate Sizing
         └── Parking Norms (ECS / 100 m²)
         │
         ▼
[Multi-Block Structural Decomposition]
         │
         ├── Floor Count Calculation: math.ceil(Target BUA / Plate)
         ├── Footprint Sizing: min(Plate, Target BUA / Floors)
         ├── Block Separation: NBC Part 4 Fire Clearance (min. 6m - 9m)
         └── Building Block Massing Envelopes
         │
         ▼
[Conceptual 3D Massing Engine]
         │
         ├── UTM Zone 43N Easting/Northing Insets
         ├── Boundary Projection back to WGS-84
         └── MapLibre RFC 7946 GeoJSON FeatureCollection
         │
         ▼
[Scenario Validator & Multi-Point Audit]
         │
         ├── FSI Compliance Check
         ├── Ground Coverage Check
         ├── 10% Recreational Ground (RG) Check
         ├── Maximum Height Clearance Check
         └── SHA-256 Provenance Hash Calculation
         │
         ▼
[SQLite Persistence & Version Control]
```

---

## 2. Statutory Deduction Arithmetic

### 2.1 Road Widening Deduction
If the survey records indicate that the abutting road is slated for gazetted widening under the PMRDA/PMC Development Plan:
$$\text{Deduction}_{\text{road}} = \text{Frontage Length} \times \frac{\text{Target Width} - \text{Existing Width}}{2}$$
In canonical screening, this is zero if the plot already abuts an adequate right-of-way.

### 2.2 Amenity Space Deduction (UDCPR Clause 3.5)
For layout plots having a gross area equal to or exceeding $1.0\text{ ha}$ ($10,000\text{ m}^2$ or $\approx 2.47\text{ acres}$):
$$\text{Amenity Space Deduction} = 0.05 \times \text{Gross Plot Area}$$
This area is surrendered or developed for municipal convenience (substations, civic amenities).

### 2.3 Net Developable Plot Area
$$\text{Net Plot Area} = \text{Gross Area} - \text{Deduction}_{\text{amenity}} - \text{Deduction}_{\text{road}}$$
*Note: The 10% Recreational Open Space (RG) is not deducted from the plot area; it is accommodated on the ground within the net plot boundaries.*

---

## 3. Floor Space & Building Block Decomposition

### 3.1 Maximum Permissible Built-Up Area
$$\text{Target BUA} = \text{Net Plot Area} \times \text{FSI}_{\text{statutory\_potential}}$$

### 3.2 Maximum Ground Footprint Limit
$$\text{Max Ground Footprint} = \text{Net Plot Area} \times \frac{\min(\text{UDCPR Max Coverage}, \text{Typology Target Coverage})}{100}$$

### 3.3 Floor Count and Tower Sizing
To prevent artificial FSI overshoot due to integer floor quantization:
1. Sizing floor plate $P_{\text{target}}$ within the typology's typical plate bounds.
2. Estimating required storeys:
   $$N_{\text{floors}} = \max\left(1, \left\lceil \frac{\text{Target BUA}}{P_{\text{target}}} \right\rceil\right)$$
3. Calibrating exact building footprint:
   $$\text{Footprint}_{\text{actual}} = \min\left(P_{\text{target}}, \frac{\text{Target BUA}}{N_{\text{floors}}}\right)$$
4. Resulting achieved BUA:
   $$\text{Achieved BUA} = \text{Footprint}_{\text{actual}} \times N_{\text{floors}} \le \text{Target BUA}$$

---

## 4. Multi-Block Fire Separation Rules (NBC 2016 Part 4)

When a development scenario comprises multiple towers or separate blocks within a single layout:
- **Low-Rise Separation** ($H \le 15\text{ m}$): Minimum clear open space between facing building facades must be at least $6.0\text{ m}$.
- **High-Rise Separation** ($H > 15\text{ m}$): Minimum clear driveway for heavy fire tenders (hydraulic platform appliances) must be at least $9.0\text{ m}$.
- The massing engine automatically positions blocks side-by-side or in a 2x2 grid, ensuring that Euclidean facade-to-facade metric distances in UTM Zone 43N satisfy this condition.

