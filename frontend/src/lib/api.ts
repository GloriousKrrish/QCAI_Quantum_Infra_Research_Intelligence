import axios from "axios";

/**
 * Axios instance configured for the QUANTUM ESTATE X FastAPI backend.
 * Uses relative "/api" by default to route through Vite reverse-proxy,
 * avoiding CORS preflight blocks and IPv4/IPv6 localhost mismatch issues.
 */
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  timeout: 60000, // 60 seconds to allow full Aer QAOA simulation + Scipy COBYLA on 19+ qubits
  headers: {
    "Content-Type": "application/json",
  },
});

// Standardized platform error interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.data?.error) {
      const errEnvelope = error.response.data.error;
      error.platformError = errEnvelope;
      error.trackingId = errEnvelope.tracking_id;
      if (errEnvelope.message) {
        error.message = errEnvelope.message;
      }
    }
    return Promise.reject(error);
  }
);

// ═══════════════════════════════════════════════════════════════════════════════
// TYPE DEFINITIONS (Synchronized with backend/app/models/schemas.py)
// ═══════════════════════════════════════════════════════════════════════════════

export type VerificationStatus =
  | "VERIFIED_OFFICIAL"
  | "VERIFIED_OPEN_DATA"
  | "USER_PROVIDED"
  | "ESTIMATED"
  | "SYNTHETIC"
  | "UNVERIFIED"
  | "UNAVAILABLE";

export type ParcelGeometryType =
  | "CENTROID_POINT"
  | "APPROXIMATE_BOUNDING_FOOTPRINT"
  | "CADASTRAL_SURVEY_POLYGON";

export type DistanceMethodology =
  | "HAVERSINE_STRAIGHT_LINE"
  | "ROAD_NETWORK_ROUTED"
  | "MANHATTAN_METRIC";

export interface ProvenanceRecord {
  source_name: string;
  source_url?: string;
  source_type: string;
  verification_status: VerificationStatus;
  last_verified: string;
  confidence_level?: number;
  notes?: string;
  methodology_reference?: string;
}

export interface InfraScores {
  water: number;
  power: number;
  sewage: number;
  road: number;
}

export interface LandParcel {
  id: string; // e.g. "PUNE-001"
  name: string; // e.g. "Wagholi East"
  location_lat: number;
  location_lng: number;
  area_acres: number;
  price_crore: number;
  water_score: number;
  electricity_score: number;
  sewage_score: number;
  road_score: number;
  projected_return_pct: number;
  zone_type: string;
  data_provenance: string;
  price_per_acre_crore?: number;
  verification_status?: VerificationStatus | string;
  surrounding_notes?: string;
  geometry_type?: ParcelGeometryType;
  geojson_geometry?: Record<string, any>;
  provenance?: ProvenanceRecord;

  // Compatibility fields for legacy and UI components
  price_cr: number;
  expected_roi_pct: number;
  return_pct: number;
  infra_scores: InfraScores;
  utility_score: number;
  infrastructure_index: number;
  water_supply_score: number;
  location: string;
  status: "Available" | "Under Review" | "Shortlisted";
  max_fsi?: number;
}

// Backward-compatibility aliases
export type Parcel = LandParcel;
export type QuantumResult = OptimizationResponse;
export type BenchmarkResult = BenchmarkComparison;
export const fetchParcelsWithinBudget = fetchParcelsByBudget;

export interface InfrastructureReport {
  parcel_id: string;
  parcel_name: string;
  water_demand_lpd: number;
  sewage_output_lpd: number;
  electricity_kva: number;
  infra_readiness_index: number;
}

export interface InfrastructureProximityPoint {
  name: string;
  facility_type: string;
  distance_km: number;
  drive_time_min: number;
  coordinates: [number, number];
  data_source: string;
  distance_methodology?: DistanceMethodology | string;
  transit_time_benchmark?: string;
  provenance?: ProvenanceRecord;
}

export interface ParcelInfrastructureAnalysis {
  parcel_id: string;
  parcel_name: string;
  coordinates: [number, number];
  nearest_highway: InfrastructureProximityPoint;
  nearest_hospital: InfrastructureProximityPoint;
  nearest_education: InfrastructureProximityPoint;
  nearest_railway: InfrastructureProximityPoint;
  nearest_airport: InfrastructureProximityPoint;
  nearest_commercial_hub: InfrastructureProximityPoint;
  all_proximity_points: InfrastructureProximityPoint[];
  accessibility_score: number;
  power_grid_status: string;
  water_network_status: string;
  sewage_network_status: string;
  road_connectivity_status: string;
  data_source: string;
  accessibility_score_methodology?: string;
  scoring_weights?: Record<string, number>;
  provenance?: ProvenanceRecord;
}

export interface FeasibilityScenarioRequest {
  development_type?: string;
  custom_target_fsi?: number;
  custom_construction_cost_sqft?: number;
  projected_selling_price_sqft?: number;
}

export interface FeasibilityScenarioResult {
  development_type: string;
  permissible_fsi: number;
  land_area_sqft: number;
  built_up_area_sqft: number;
  construction_cost_per_sqft: number;
  land_acquisition_cost_crore: number;
  construction_cost_crore: number;
  infra_and_approvals_cost_crore: number;
  contingency_cost_crore: number;
  total_project_cost_crore: number;
  projected_selling_price_sqft: number;
  projected_gdv_crore: number;
  estimated_margin_crore: number;
  roi_pct: number;
  estimated_duration_months: number;
  infrastructure_requirements: string[];
  development_constraints: string[];
  disclaimer: string;
  regulatory_applicability_note?: string;
  provenance?: ProvenanceRecord;
}

export interface FinancialScenarioItem {
  scenario_name: string;
  projected_gdv_crore: number;
  total_project_cost_crore: number;
  net_profit_crore: number;
  margin_pct: number;
  roi_pct: number;
  assumptions_summary: string;
}

export interface CashFlowYear {
  year: number;
  milestone: string;
  outflow_crore: number;
  inflow_crore: number;
  net_cashflow_crore: number;
}

export interface FinancialAnalysisResponse {
  parcel_id: string;
  parcel_name: string;
  land_cost_crore: number;
  baseline_scenario: FeasibilityScenarioResult;
  scenarios: Record<string, FinancialScenarioItem>;
  cashflow_timeline: CashFlowYear[];
  break_even_sales_pct: number;
  assumptions: Record<string, any>;
}

export interface QuantumParticipationInfo {
  parcel_id: string;
  parcel_name: string;
  is_eligible: boolean;
  utility_score: number;
  budget_consumption_crore: number;
  risk_factor: number;
  included_in_baseline_qaoa: boolean;
  qaoa_solution_bitstring: string;
  optimization_notes: string;
}

export interface ParcelDetailedProfile {
  parcel: LandParcel;
  price_per_acre_crore: number;
  verification_status: string;
  data_source: string;
  geographic_summary: Record<string, any>;
  infrastructure_summary: InfrastructureReport;
  infrastructure_analysis: ParcelInfrastructureAnalysis;
  feasibility: FeasibilityScenarioResult;
  financials: FinancialAnalysisResponse;
  quantum_participation: QuantumParticipationInfo;
  provenance_audit?: any;
}

export interface QUBOProblem {
  Q_matrix: number[][];
  offset: number;
  num_variables: number;
  variable_names: string[];
}

export interface ComplexNumber {
  real: number;
  imag: number;
}

export interface GateSpec {
  id: string;
  name: string;
  category: string;
  num_qubits: number;
  is_parameterized: boolean;
  default_param?: number;
  symbol: string;
  latex: string;
  description: string;
  effect: string;
  matrix: ComplexNumber[][];
}

export interface GateOperation {
  gate: string;
  targets: number[];
  controls?: number[];
  params?: Record<string, number> | number[] | number;
}

export interface StateAmplitude {
  index: number;
  bitstring: string;
  ket: string;
  real: number;
  imag: number;
  magnitude: number;
  probability: number;
  phase_rad: number;
  phase_deg: number;
}

export interface MeasurementDistribution {
  bitstring: string;
  count: number;
  frequency: number;
  percentage: number;
}

export interface BlochVectorData {
  x: number;
  y: number;
  z: number;
  length: number;
}

export interface SphericalCoordsData {
  theta_rad: number;
  theta_pi: number;
  phi_rad: number;
  phi_pi: number;
}

export interface QubitBlochInfo {
  qubit_index: number;
  bloch_vector: BlochVectorData;
  spherical_coords: SphericalCoordsData;
  purity: number;
  state_classification: "PURE" | "MIXED" | "MAXIMALLY_MIXED";
  description: string;
  prob_0: number;
  prob_1: number;
  density_matrix: ComplexNumber[][];
}

export interface CircuitSimulateResponse {
  num_qubits: number;
  num_clbits: number;
  circuit_depth: number;
  total_gate_count: number;
  ops_breakdown: Record<string, number>;
  is_entangled: boolean;
  shots_requested: number;
  execution_time_ms: number;
  simulator_backend: string;
  statevector: StateAmplitude[];
  top_states: StateAmplitude[];
  measurements: MeasurementDistribution[];
  qubit_bloch_vectors: QubitBlochInfo[];
}

export interface ExperimentTemplate {
  id: string;
  name: string;
  category: string;
  num_qubits: number;
  objective: string;
  formula: string;
  circuit: GateOperation[];
  expected_state: string;
  explanation: string;
}

export interface QAOAResult {
  optimal_bitstring: string;
  optimal_value: number;
  top_bitstrings: string[];
  probabilities: Record<string, number>;
  execution_time_ms: number;
  circuit_depth: number;
  num_qubits: number;
  optimal_parameters?: {
    gammas: number[];
    betas: number[];
  };
}

export interface SolutionDecoding {
  selected_parcels: string[];
  total_cost_crore: number;
  total_utility: number;
  budget_compliant: boolean;
}

export interface ClassicalResult {
  method: string;
  optimal_value: number;
  optimal_solution: string;
  execution_time_ms: number;
}

export interface BenchmarkComparison {
  qaoa_result: QAOAResult;
  classical_results: ClassicalResult[];
  qaoa_decoded: SolutionDecoding;
  classical_decoded: SolutionDecoding;
  approximation_ratio: number;
  budget_compliance: boolean;
}

export interface OptimizationResponse {
  qaoa_result: QAOAResult;
  qubo_formulation: QUBOProblem;
  decoded_solution: SolutionDecoding;
  budget_crore: number;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 03 ADVANCED QUANTUM MECHANICS & RESEARCH LAB TYPES
// ═══════════════════════════════════════════════════════════════════════════════

export interface StateEvolutionRequest {
  hamiltonian_type?: string;
  initial_state_name?: string;
  custom_initial_state?: ComplexNumber[];
  omega?: number;
  b_field?: { x: number; y: number; z: number };
  j_coupling?: number;
  total_time?: number;
  num_steps?: number;
}

export interface StateEvolutionResponse {
  num_qubits: number;
  hamiltonian_type: string;
  formula_latex: string;
  energy_expectation: number;
  eigenvalues: number[];
  energy_gap: number;
  recurrence_period: number | null;
  total_time: number;
  num_steps: number;
  initial_overlap_final: number;
  trajectory: Array<{
    time: number;
    probabilities: number[];
    amplitudes: StateAmplitude[];
    bloch_vector?: BlochVectorData;
  }>;
}

export interface DensityMatrixAnalyzeRequest {
  preset?: string;
  matrix_data?: ComplexNumber[][];
}

export interface DensityMatrixAnalyzeResponse {
  dimension: number;
  num_qubits: number;
  is_hermitian: boolean;
  trace: number;
  is_unit_trace: boolean;
  is_positive_semidefinite: boolean;
  eigenvalues: number[];
  purity: number;
  rank: number;
  classification: "PURE" | "MIXED" | "MAXIMALLY_MIXED";
  reduced_density_matrix_A?: ComplexNumber[][];
  reduced_density_matrix_B?: ComplexNumber[][];
  purity_subsystem_A?: number;
  purity_subsystem_B?: number;
  matrix: ComplexNumber[][];
}

export interface MeasurementExperimentRequest {
  operations?: GateOperation[];
  num_qubits?: number;
  basis?: "Z" | "X" | "Y";
  shots?: number;
  simulate_collapse_outcome?: string;
}

export interface MeasurementExperimentResponse {
  num_qubits: number;
  basis: string;
  theoretical_outcomes: Array<{ bitstring: string; theoretical_prob: number }>;
  sampled_measurements: MeasurementDistribution[];
  collapsed_outcome?: string;
  collapsed_statevector?: StateAmplitude[];
  post_measurement_bloch_vectors?: QubitBlochInfo[];
}

export interface InterferenceSimulateRequest {
  phase_theta?: number;
  shots?: number;
  include_sweep?: boolean;
  sweep_steps?: number;
}

export interface InterferenceSimulateResponse {
  phase_theta_rad: number;
  theoretical_probabilities: { "0": number; "1": number };
  sampled_counts: { "0": number; "1": number };
  interference_regime: "CONSTRUCTIVE" | "DESTRUCTIVE" | "INTERMEDIATE";
  quantum_interference_contrast: number;
  classical_expectation_p0: number;
  sweep_curve?: Array<{
    theta_rad: number;
    theta_deg: number;
    theoretical_p0: number;
    sampled_p0: number;
  }>;
}

export interface QuantumInformationRequest {
  state_a_preset?: string;
  state_b_preset?: string;
  custom_state_a?: ComplexNumber[][];
  custom_state_b?: ComplexNumber[][];
}

export interface QuantumInformationResponse {
  state_A: {
    name: string;
    purity: number;
    von_neumann_entropy: number;
    shannon_entropy: number;
    classification: string;
    eigenvalues: number[];
  };
  state_B: {
    name: string;
    purity: number;
    von_neumann_entropy: number;
    shannon_entropy: number;
    classification: string;
    eigenvalues: number[];
  };
  relational_metrics: {
    fidelity_F: number;
    squared_fidelity_F: number;
    trace_distance_D: number;
    fuchs_van_de_graaf_bounds: {
      lower_bound: number;
      trace_distance: number;
      upper_bound: number;
      is_satisfied: boolean;
    };
  };
}

export interface EntanglementAnalyzeRequest {
  preset?: string;
  werner_parameter_p?: number;
}

export interface EntanglementAnalyzeResponse {
  preset: string;
  num_qubits: number;
  schmidt_decomposition?: {
    schmidt_rank: number;
    schmidt_coefficients: number[];
    entanglement_entropy: number;
  };
  concurrence: number;
  negativity: number;
  logarithmic_negativity: number;
  entanglement_classification: "ENTANGLED" | "SEPARABLE" | "BOUND_ENTANGLED";
  werner_critical_threshold?: number;
  explanation: string;
}

export interface NoiseSimulateRequest {
  operations?: GateOperation[];
  num_qubits?: number;
  noise_type?: string;
  error_prob?: number;
  gamma?: number;
  lambda_param?: number;
  shots?: number;
}

export interface NoiseSimulateResponse {
  noise_type: string;
  num_qubits: number;
  shots: number;
  ideal_measurements: MeasurementDistribution[];
  noisy_measurements: MeasurementDistribution[];
  total_variation_distance: number;
  noisy_purity_estimate: number;
  distribution_comparison: Array<{
    bitstring: string;
    ideal_frequency: number;
    noisy_frequency: number;
    delta: number;
  }>;
}

export interface DecoherenceSimulateRequest {
  initial_state_name?: string;
  t1_us?: number;
  t2_us?: number;
  total_time_us?: number;
  num_steps?: number;
}

export interface DecoherenceSimulateResponse {
  initial_state: string;
  t1_us: number;
  t2_us: number;
  physical_constraint_satisfied: boolean;
  trajectory: Array<{
    time_us: number;
    bloch_vector: BlochVectorData;
    purity: number;
    von_neumann_entropy: number;
    rho_00: number;
    rho_11: number;
    abs_rho_01: number;
  }>;
}

export interface ErrorCorrectionRequest {
  code_type?: "bit_flip" | "phase_flip";
  error_qubit?: number | null;
  initial_state_theta?: number;
  shots?: number;
}

export interface ErrorCorrectionResponse {
  code_type: string;
  initial_state_theta_rad: number;
  error_qubit_injected: number | null;
  syndrome_measurements: Record<string, number>;
  expected_syndrome: string;
  syndrome_table: Record<string, string>;
  is_corrected: boolean;
  logical_fidelity: number;
  circuit_steps: string[];
  code_limitations?: string;
  coherent_recovery_method?: string;
  recovered_logical_probabilities?: Record<string, number>;
  theoretical_input_probabilities?: Record<string, number>;
}

export interface QuantumChannelRequest {
  channel_type?: string;
  input_state_preset?: string;
  param_p?: number;
  gamma?: number;
  lambda_param?: number;
}

export interface QuantumChannelResponse {
  channel_type: string;
  num_kraus_operators: number;
  is_trace_preserving: boolean;
  input_purity: number;
  output_purity: number;
  state_fidelity: number;
  bloch_shrinkage: {
    x_scale: number;
    y_scale: number;
    z_scale: number;
    z_shift: number;
  };
  kraus_operators: ComplexNumber[][][];
}

export interface TomographyRequest {
  operations?: GateOperation[];
  shots?: number;
}

export interface TomographyResponse {
  shots_per_basis: number;
  pauli_measurements: {
    x: { expected_val: number; prob_plus: number; prob_minus: number; std_err?: number };
    y: { expected_val: number; prob_plus_i: number; prob_minus_i: number; std_err?: number };
    z: { expected_val: number; prob_0: number; prob_1: number; std_err?: number };
  };
  reconstructed_bloch_vector: BlochVectorData;
  raw_bloch_vector?: BlochVectorData;
  true_bloch_vector: BlochVectorData;
  reconstructed_density_matrix: ComplexNumber[][];
  fidelity_reconstructed: number;
  fidelity_raw?: number;
  fidelity_projected?: number;
  is_raw_psd?: boolean;
  is_psd_projected?: boolean;
  purity_reconstructed: number;
  trace_distance: number;
  statistical_notice?: string;
}

export interface WorkflowResponse {
  parcels_evaluated: LandParcel[];
  infrastructure_reports: InfrastructureReport[];
  qubo_formulation: QUBOProblem;
  benchmark: BenchmarkComparison;
  recommendation: {
    budget_requested_cr: number;
    method: string;
    selected_parcels: string[];
    total_investment_crore: number;
    budget_remaining_crore: number;
    portfolio_utility_score: number;
    budget_compliant: boolean;
    approximation_ratio: number;
    quantum_advantage_note: string;
    utility_breakdown: Record<string, number>;
    classical_comparison: any;
  };
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 1.8 REAL GEOGRAPHIC INTELLIGENCE ENGINE (RGIE) SCHEMAS
// ═══════════════════════════════════════════════════════════════════════════════

export interface GeospatialSource {
  id: string;
  name: string;
  publisher: string;
  source_url: string;
  date_accessed: string;
  publication_date?: string;
  geographic_coverage: string;
  coordinate_reference_system: string;
  projected_crs?: string;
  license: string;
  permitted_usage: string;
  update_frequency: string;
  provenance_tier: VerificationStatus;
  confidence_level: number;
  features_extracted: string[];
  quality_limitations: string;
}

export interface GeospatialSourcesResponse {
  sources_count: number;
  sources: GeospatialSource[];
}

export interface GeospatialFeature {
  type: "Feature";
  id?: string;
  geometry: {
    type: string;
    coordinates: any;
  };
  properties: Record<string, any>;
}

export interface GeospatialFeatureCollection {
  type: "FeatureCollection";
  features: GeospatialFeature[];
  properties?: Record<string, any>;
}

export interface GeospatialInfrastructureResponse {
  corridors: GeospatialFeatureCollection;
  water_bodies: GeospatialFeatureCollection;
  planning_zones: GeospatialFeatureCollection;
}

export interface GeospatialAnalyzeRequest {
  lat: number;
  lng: number;
  parcel_id?: string;
  parcel_name?: string;
  custom_weights?: Record<string, number>;
}

export interface GeospatialAnalyzeResponse {
  query_coordinates: { lat: number; lng: number };
  utm_zone_43n?: {
    easting_m: number;
    northing_m: number;
    crs: string;
    description: string;
  };
  parcel_metadata: { parcel_id?: string; parcel_name?: string };
  administrative_jurisdiction: {
    within_pmrda_region: boolean;
    within_pmc_corporation: boolean;
    within_pcmc_corporation: boolean;
    primary_planning_authority: string;
    applicable_regulations: string;
  };
  environmental_and_zoning: {
    intersected_planning_zones: string[];
    within_floodline_zone: boolean;
    within_defence_buffer: boolean;
    clearance_recommendations: (string | null)[];
  };
  nearest_infrastructure: {
    highway: any;
    hospital: any;
    education: any;
    railway: any;
    airport: any;
    commercial_hub: any;
  };
  road_network_routing: {
    to_nearest_highway?: {
      straight_line_distance_km: number;
      network_distance_km: number;
      circuity_factor: number;
      free_flow_time_minutes: number;
      peak_travel_time_minutes: number;
      route_path: string[];
      methodology: string;
    };
    to_nearest_commercial_hub?: {
      straight_line_distance_km: number;
      network_distance_km: number;
      circuity_factor: number;
      free_flow_time_minutes: number;
      peak_travel_time_minutes: number;
      route_path: string[];
      methodology: string;
    };
  };
  geographic_suitability: {
    final_suitability_score: number;
    base_score_before_penalties: number;
    classification: string;
    data_completeness_percent: number;
    is_data_complete: boolean;
    factors: Array<{
      factor_name: string;
      weight: number;
      input_distance_km: number | null;
      normalized_score: number;
      weighted_points: number;
      data_available: boolean;
    }>;
    environmental_penalties: Array<{
      constraint: string;
      penalty_points: number;
      regulatory_basis: string;
      impact: string;
    }>;
    total_penalty_points: number;
    methodology: {
      model_type: string;
      normalization: string;
      disclaimer: string;
    };
  };
  scientific_disclaimer: string;
}

export interface GeoJSONImportRequest {
  geojson_data: Record<string, any>;
  parcel_name?: string;
  asking_price_crore?: number;
  check_pmrda_boundary?: boolean;
}

export interface GeoJSONImportResponse {
  is_valid: boolean;
  parcel_id: string;
  parcel_name: string;
  centroid: [number, number];
  area_acres: number;
  area_sq_meters: number;
  normalized_geojson: Record<string, any>;
  provenance_tier: string;
  statutory_warning: string;
}

// ═══════════════════════════════════════════════════════════════════════════════
// HELPER: Normalize LandParcel to ensure all computed UI fields are populated
// ═══════════════════════════════════════════════════════════════════════════════

export function normalizeParcel(raw: Partial<LandParcel> & { id: string | number; name: string }): LandParcel {
  const price = typeof raw.price_crore === "number" ? raw.price_crore : (raw.price_cr ?? 10.0);
  const area = raw.area_acres ?? 5.0;
  const pricePerAcre = raw.price_per_acre_crore ?? Number((price / area).toFixed(2));
  const ret = typeof raw.projected_return_pct === "number" ? raw.projected_return_pct : (raw.return_pct ?? 15.0);
  const w = raw.water_score ?? raw.infra_scores?.water ?? 0.8;
  const e = raw.electricity_score ?? raw.infra_scores?.power ?? 0.85;
  const s = raw.sewage_score ?? raw.infra_scores?.sewage ?? 0.75;
  const r = raw.road_score ?? raw.infra_scores?.road ?? 0.85;

  const infra_readiness = 0.25 * w + 0.25 * e + 0.20 * s + 0.30 * r;
  const norm_return = Math.min(ret / 30.0, 1.0);
  const computed_utility = 0.60 * infra_readiness + 0.40 * norm_return;

  return {
    id: String(raw.id),
    name: raw.name,
    location_lat: raw.location_lat ?? 18.5204,
    location_lng: raw.location_lng ?? 73.8567,
    area_acres: area,
    price_crore: price,
    price_per_acre_crore: pricePerAcre,
    water_score: w,
    electricity_score: e,
    sewage_score: s,
    road_score: r,
    projected_return_pct: ret,
    zone_type: raw.zone_type ?? "mixed",
    data_provenance: raw.data_provenance ?? "Pune Municipal Corporation / IGR Maharashtra Cadastral Baseline",
    verification_status: raw.verification_status ?? "PMRDA Centroid Ref (Illustrative Envelope)",
    surrounding_notes: raw.surrounding_notes ?? `${raw.name} corridor in PMRDA planning boundary.`,

    // Aliases
    price_cr: price,
    expected_roi_pct: ret,
    return_pct: ret,
    infra_scores: { water: w, power: e, sewage: s, road: r },
    utility_score: raw.utility_score ?? Number(computed_utility.toFixed(4)),
    infrastructure_index: raw.infrastructure_index ?? Number(infra_readiness.toFixed(4)),
    water_supply_score: w,
    location: raw.location ?? `${raw.name}, Pune PMRDA`,
    status: raw.status ?? (ret >= 18 ? "Shortlisted" : "Available"),
    max_fsi: raw.max_fsi ?? (raw.zone_type === "commercial" ? 2.5 : 2.0),
  };
}

// ═══════════════════════════════════════════════════════════════════════════════
// API CLIENT FUNCTIONS
// ═══════════════════════════════════════════════════════════════════════════════

export interface ParcelSearchParams {
  search?: string;
  zone_type?: string;
  min_price?: number;
  max_price?: number;
  min_area?: number;
  max_area?: number;
  sort_by?: "price_asc" | "price_desc" | "area_asc" | "area_desc" | "utility_desc" | "price_per_acre_asc";
}

/**
 * Fetch all Pune land parcels with optional search, filters, and sorting.
 */
export async function fetchParcels(params?: ParcelSearchParams): Promise<LandParcel[]> {
  const { data } = await api.get<LandParcel[]>("/parcels", { params });
  return data.map(normalizeParcel);
}

/**
 * Filter parcels by per-parcel price cap.
 */
export async function fetchParcelsByBudget(budget_crore: number): Promise<LandParcel[]> {
  const { data } = await api.get<LandParcel[]>(`/parcels/budget/${budget_crore}`);
  return data.map(normalizeParcel);
}

/**
 * Fetch complete detailed intelligence profile for a selected parcel.
 */
export async function fetchParcelProfile(parcelId: string): Promise<ParcelDetailedProfile> {
  const { data } = await api.get<ParcelDetailedProfile>(`/parcels/${encodeURIComponent(parcelId)}`);
  data.parcel = normalizeParcel(data.parcel);
  return data;
}

/**
 * Fetch multi-sector infrastructure proximity analysis for a parcel.
 */
export async function fetchParcelInfrastructure(parcelId: string): Promise<ParcelInfrastructureAnalysis> {
  const { data } = await api.get<ParcelInfrastructureAnalysis>(`/parcels/${encodeURIComponent(parcelId)}/infrastructure`);
  return data;
}

/**
 * Calculate development feasibility scenario under custom or default assumptions.
 */
export async function calculateFeasibility(
  parcelId: string,
  request?: FeasibilityScenarioRequest
): Promise<FeasibilityScenarioResult> {
  const { data } = await api.post<FeasibilityScenarioResult>(
    `/parcels/${encodeURIComponent(parcelId)}/feasibility`,
    request ?? {}
  );
  return data;
}

/**
 * Simulate multi-tier financial scenarios (Conservative, Baseline, Optimistic) and cash flows.
 */
export async function calculateFinancials(
  parcelId: string,
  request?: FeasibilityScenarioRequest
): Promise<FinancialAnalysisResponse> {
  const { data } = await api.post<FinancialAnalysisResponse>(
    `/parcels/${encodeURIComponent(parcelId)}/financial`,
    request ?? {}
  );
  return data;
}

/**
 * Fetch deterministic IS 1172 infrastructure sizing reports for all parcels.
 */
export async function fetchInfrastructureReports(): Promise<InfrastructureReport[]> {
  const { data } = await api.get<InfrastructureReport[]>("/parcels/infrastructure");
  return data;
}

/**
 * Execute real QAOA portfolio optimization on Qiskit Aer.
 */
export async function runQuantumOptimization(params: {
  budget_crore: number;
  qaoa_p?: number;
  qaoa_shots?: number;
  lambda_budget?: number;
  lambda_risk?: number;
}): Promise<OptimizationResponse> {
  const { data } = await api.post<OptimizationResponse>("/quantum/optimize", {
    budget_crore: params.budget_crore,
    qaoa_p: params.qaoa_p ?? 2,
    qaoa_shots: params.qaoa_shots ?? 4096,
    lambda_budget: params.lambda_budget ?? 10.0,
    lambda_risk: params.lambda_risk ?? 1.0,
  });
  return data;
}

/**
 * Run QAOA vs Classical (Exact MILP & Simulated Annealing) Benchmark.
 */
export async function runBenchmark(budget_crore: number): Promise<BenchmarkComparison> {
  const { data } = await api.get<BenchmarkComparison>(`/quantum/benchmark/${budget_crore}`);
  return data;
}

/**
 * Execute full 9-step Pune Development Workflow.
 */
export async function runPuneWorkflow(params: {
  budget_crore: number;
  zone_filter?: string;
  qaoa_p?: number;
  qaoa_shots?: number;
}): Promise<WorkflowResponse> {
  const { data } = await api.post<WorkflowResponse>("/workflow/pune-development", {
    budget_crore: params.budget_crore,
    zone_filter: params.zone_filter,
    qaoa_p: params.qaoa_p ?? 2,
    qaoa_shots: params.qaoa_shots ?? 4096,
  });
  return data;
}

/**
 * Fetch platform-wide data provenance and verification audit summary.
 */
export async function fetchProvenanceAudit(): Promise<any> {
  const { data } = await api.get("/parcels/provenance/audit");
  return data;
}

/**
 * Query real-time OpenStreetMap amenities via Overpass API for a parcel.
 */
export async function fetchOverpassAmenities(
  parcelId: string,
  radiusMeters: number = 5000
): Promise<any> {
  const { data } = await api.get(`/parcels/${encodeURIComponent(parcelId)}/overpass`, {
    params: { radius_meters: radiusMeters },
  });
  return data;
}

/**
 * Fetch catalog of supported quantum gates and their unitary matrices.
 */
export async function fetchQuantumGates(): Promise<GateSpec[]> {
  const { data } = await api.get<GateSpec[]>("/quantum/gates");
  return data;
}

/**
 * Fetch specification for a single quantum gate by ID.
 */
export async function fetchQuantumGate(gateId: string): Promise<GateSpec> {
  const { data } = await api.get<GateSpec>(`/quantum/gates/${encodeURIComponent(gateId)}`);
  return data;
}

/**
 * Execute custom quantum circuit on Qiskit Aer simulator.
 */
export async function simulateQuantumCircuit(params: {
  num_qubits: number;
  operations: GateOperation[];
  shots?: number;
}): Promise<CircuitSimulateResponse> {
  const { data } = await api.post<CircuitSimulateResponse>("/quantum/circuit/simulate", {
    num_qubits: params.num_qubits,
    operations: params.operations,
    shots: params.shots ?? 1024,
  });
  return data;
}

/**
 * Fetch pre-loaded reproducible quantum experiments.
 */
export async function fetchQuantumExperiments(): Promise<ExperimentTemplate[]> {
  const { data } = await api.get<ExperimentTemplate[]>("/quantum/experiments");
  return data;
}

/**
 * Fetch single quantum experiment template by ID.
 */
export async function fetchQuantumExperiment(expId: string): Promise<ExperimentTemplate> {
  const { data } = await api.get<ExperimentTemplate>(`/quantum/experiments/${encodeURIComponent(expId)}`);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 03 ADVANCED QUANTUM MECHANICS & RESEARCH LAB CLIENT FUNCTIONS
// ═══════════════════════════════════════════════════════════════════════════════

/**
 * Simulate continuous-time Hamiltonian state evolution U(t) = exp(-i H t / ħ).
 */
export async function simulateStateEvolution(
  params: StateEvolutionRequest
): Promise<StateEvolutionResponse> {
  const { data } = await api.post<StateEvolutionResponse>("/quantum/evolution/simulate", params);
  return data;
}

/**
 * Validate and analyze density matrix spectral properties (Hermiticity, trace, purity, partial trace).
 */
export async function analyzeDensityMatrix(
  params: DensityMatrixAnalyzeRequest
): Promise<DensityMatrixAnalyzeResponse> {
  const { data } = await api.post<DensityMatrixAnalyzeResponse>("/quantum/density/analyze", params);
  return data;
}

/**
 * Execute projective quantum measurement in Z, X, or Y basis with state collapse.
 */
export async function executeMeasurement(
  params: MeasurementExperimentRequest
): Promise<MeasurementExperimentResponse> {
  const { data } = await api.post<MeasurementExperimentResponse>("/quantum/measurement/execute", params);
  return data;
}

/**
 * Simulate Mach-Zehnder wave interference with phase sweep fringe curves.
 */
export async function simulateInterference(
  params: InterferenceSimulateRequest
): Promise<InterferenceSimulateResponse> {
  const { data } = await api.post<InterferenceSimulateResponse>("/quantum/interference/simulate", params);
  return data;
}

/**
 * Analyze quantum information: Von Neumann entropy, fidelity, trace distance, Fuchs-van de Graaf bounds.
 */
export async function analyzeQuantumInformation(
  params: QuantumInformationRequest
): Promise<QuantumInformationResponse> {
  const { data } = await api.post<QuantumInformationResponse>("/quantum/information/analyze", params);
  return data;
}

/**
 * Advanced entanglement analysis: Schmidt decomposition, concurrence, and PPT negativity.
 */
export async function analyzeEntanglement(
  params: EntanglementAnalyzeRequest
): Promise<EntanglementAnalyzeResponse> {
  const { data } = await api.post<EntanglementAnalyzeResponse>("/quantum/entanglement/analyze", params);
  return data;
}

/**
 * Simulate quantum circuit under Qiskit Aer noise models with ideal vs noisy comparison.
 */
export async function simulateNoise(
  params: NoiseSimulateRequest
): Promise<NoiseSimulateResponse> {
  const { data } = await api.post<NoiseSimulateResponse>("/quantum/noise/simulate", params);
  return data;
}

/**
 * Simulate T1 relaxation and T2 dephasing trajectory on the Bloch sphere.
 */
export async function simulateDecoherence(
  params: DecoherenceSimulateRequest
): Promise<DecoherenceSimulateResponse> {
  const { data } = await api.post<DecoherenceSimulateResponse>("/quantum/decoherence/simulate", params);
  return data;
}

/**
 * Execute 3-qubit bit-flip or phase-flip quantum error correction code.
 */
export async function executeErrorCorrection(
  params: ErrorCorrectionRequest
): Promise<ErrorCorrectionResponse> {
  const { data } = await api.post<ErrorCorrectionResponse>("/quantum/error-correction/execute", params);
  return data;
}

/**
 * Apply completely positive trace-preserving (CPTP) quantum channel via Kraus operators.
 */
export async function applyQuantumChannel(
  params: QuantumChannelRequest
): Promise<QuantumChannelResponse> {
  const { data } = await api.post<QuantumChannelResponse>("/quantum/channel/apply", params);
  return data;
}

/**
 * Perform single-qubit quantum state tomography via Pauli basis measurements.
 */
export async function reconstructTomography(
  params: TomographyRequest
): Promise<TomographyResponse> {
  const { data } = await api.post<TomographyResponse>("/quantum/tomography/reconstruct", params);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 1.8 REAL GEOGRAPHIC INTELLIGENCE ENGINE (RGIE) API CLIENT
// ═══════════════════════════════════════════════════════════════════════════════

/**
 * Health check for the Real Geographic Intelligence Engine.
 */
export async function getGeospatialHealth(): Promise<any> {
  const { data } = await api.get("/geospatial/health");
  return data;
}

/**
 * List catalog of verified geographic data sources and statutory datasets.
 */
export async function getGeospatialSources(): Promise<GeospatialSourcesResponse> {
  const { data } = await api.get<GeospatialSourcesResponse>("/geospatial/sources");
  return data;
}

/**
 * Get administrative boundary GeoJSON FeatureCollections (PMRDA, PMC, PCMC).
 */
export async function getGeospatialBoundaries(): Promise<GeospatialFeatureCollection> {
  const { data } = await api.get<GeospatialFeatureCollection>("/geospatial/boundaries");
  return data;
}

/**
 * Get infrastructure corridors (Expressway, Metro), rivers, and planning zones.
 */
export async function getGeospatialInfrastructure(): Promise<GeospatialInfrastructureResponse> {
  const { data } = await api.get<GeospatialInfrastructureResponse>("/geospatial/infrastructure");
  return data;
}

/**
 * Query features within radius meters of (lat, lng).
 */
export async function getNearbyGeospatialFeatures(
  lat: number,
  lng: number,
  radiusMeters: number = 5000,
  category?: string
): Promise<any[]> {
  const params: Record<string, any> = { lat, lng, radius_meters: radiusMeters };
  if (category) params.category = category;
  const { data } = await api.get<any[]>("/geospatial/features/nearby", { params });
  return data;
}

/**
 * Run comprehensive geographic intelligence analysis for a parcel or coordinates.
 */
export async function analyzeGeospatialLocation(
  params: GeospatialAnalyzeRequest
): Promise<GeospatialAnalyzeResponse> {
  const { data } = await api.post<GeospatialAnalyzeResponse>("/geospatial/analyze", params);
  return data;
}

/**
 * Import, validate (RFC 7946), and normalize user-supplied GeoJSON parcel geometry.
 */
export async function importUserGeoJSON(
  params: GeoJSONImportRequest
): Promise<GeoJSONImportResponse> {
  const { data } = await api.post<GeoJSONImportResponse>("/geospatial/import/geojson", params);
  return data;
}

/**
 * Lookup formal provenance record for any geographic feature.
 */
export async function getGeospatialProvenance(
  featureId: string
): Promise<ProvenanceRecord> {
  const { data } = await api.get<ProvenanceRecord>(`/geospatial/provenance/${featureId}`);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// REAL-WORLD MAPLIBRE GL JS & DIGITAL TWIN CLIENT
// ═══════════════════════════════════════════════════════════════════════════════

export interface MapConfigResponse {
  engine: string;
  default_view: {
    center: [number, number];
    zoom: number;
    min_zoom: number;
    max_zoom: number;
    pitch: number;
    max_pitch: number;
    bearing: number;
  };
  coordinate_reference_systems: {
    geographic: string;
    projected_metric: string;
  };
  styles: Array<{
    id: string;
    name: string;
    description: string;
    attribution: string;
    url?: string;
    raster_tiles?: string[];
    is_default: boolean;
  }>;
  statutory_attribution: string;
}

export interface MapHealthResponse {
  status: string;
  map_renderer: string;
  cached_building_footprints: number;
  geocoding_localities_count: number;
  administrative_layers_available: boolean;
  infrastructure_corridors_available: boolean;
}

export interface MapLayerItem {
  id: string;
  name: string;
  type: string;
  source: string;
  coverage: string;
  default_visible: boolean;
  provenance_tier: string;
  "3d_capabilities"?: string;
  capabilities_3d?: string;
}

export interface MapSearchLocality {
  name: string;
  coordinates: [number, number]; // [lng, lat]
  lat: number;
  lng: number;
  type: string;
  jurisdiction: string;
  source: string;
  suggested_zoom: number;
}

export interface MapFeatureInspectRequest {
  lat: number;
  lng: number;
  feature_id?: string;
  feature_name?: string;
  feature_type?: string;
}

export interface MapFeatureInspectResponse {
  feature_identity: {
    feature_id: string;
    name: string;
    feature_type: string;
    provenance_status: string;
    data_source: string;
  };
  coordinates: {
    wgs84: { lat: number; lng: number };
    utm_zone_43n: {
      easting_m: number;
      northing_m: number;
      crs: string;
      projection: string;
    };
  };
  administrative_jurisdiction: {
    within_pmrda_region: boolean;
    within_pmc_corporation: boolean;
    within_pcmc_corporation: boolean;
    primary_planning_authority: string;
    applicable_regulations: string;
  };
  environmental_constraints: {
    intersected_planning_zones: string[];
    within_floodline_zone: boolean;
    within_defence_buffer: boolean;
    clearance_recommendations: (string | null)[];
  };
  nearest_infrastructure: {
    highway: any;
    hospital: any;
    education: any;
    railway: any;
    commercial_hub: any;
  };
  road_network_routing: {
    to_nearest_highway?: any;
    to_nearest_commercial_hub?: any;
  };
  data_notice: {
    is_cadastral_title: boolean;
    disclaimer: string;
  };
}

export interface MapOptimizationRequest {
  budget_crore: number;
  candidate_parcel_ids?: string[];
  qaoa_p?: number;
  qaoa_shots?: number;
}

export interface MapOptimizationResponse {
  optimization_metadata: {
    budget_crore: number;
    qaoa_layers_p: number;
    shots: number;
    candidate_count: number;
  };
  quantum_qaoa_result: {
    optimal_bitstring: string;
    optimal_energy: number;
    execution_time_ms: number;
    selected_parcels: string[];
    total_investment_crore: number;
    remaining_budget_crore: number;
    portfolio_utility: number;
    budget_compliant: boolean;
    engine: string;
  };
  classical_baseline_result: {
    method: string;
    optimal_bitstring: string;
    optimal_energy: number;
    execution_time_ms: number;
    selected_parcels: string[];
    total_investment_crore: number;
  };
  comparative_analysis: {
    approximation_ratio: number;
    ratio_percentage: number;
    agreement_with_classical: boolean;
    scientific_disclosure: string;
  };
  winning_parcels_for_map: Array<{
    id: string;
    name: string;
    lat: number;
    lng: number;
    price_crore: number;
    area_acres: number;
    projected_return_pct: number;
    utility_score: number;
    zone_type: string;
  }>;
}

/**
 * Fetch MapLibre GL configuration and styles.
 */
export async function getMapConfig(): Promise<MapConfigResponse> {
  const { data } = await api.get<MapConfigResponse>("/map/config");
  return data;
}

/**
 * Fetch MapLibre engine health status.
 */
export async function getMapHealth(): Promise<MapHealthResponse> {
  const { data } = await api.get<MapHealthResponse>("/map/health");
  return data;
}

/**
 * Fetch available map layers catalog.
 */
export async function getMapLayers(): Promise<MapLayerItem[]> {
  const { data } = await api.get<MapLayerItem[]>("/map/layers");
  return data;
}

/**
 * Fetch authentic OpenStreetMap-aligned building footprints for Pune.
 */
export async function getMapBuildings(): Promise<GeospatialFeatureCollection> {
  const { data } = await api.get<GeospatialFeatureCollection>("/map/buildings");
  return data;
}

/**
 * Perform genuine geocoding search for Pune localities.
 */
export async function searchMapLocalities(query: string): Promise<MapSearchLocality[]> {
  const { data } = await api.get<MapSearchLocality[]>("/map/search", { params: { q: query } });
  return data;
}

/**
 * Deeply inspect a clicked map feature or coordinate location.
 */
export async function inspectMapFeature(
  params: MapFeatureInspectRequest
): Promise<MapFeatureInspectResponse> {
  const { data } = await api.post<MapFeatureInspectResponse>("/map/features/inspect", params);
  return data;
}

/**
 * Execute map-driven comparative classical vs QAOA optimization.
 */
export async function executeMapOptimization(
  params: MapOptimizationRequest
): Promise<MapOptimizationResponse> {
  const { data } = await api.post<MapOptimizationResponse>("/map/optimization/workflow", params);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════
// PHASE 04 — QUANTUM-CLASSICAL OPTIMIZATION ENGINE APIS
// ═══════════════════════════════════════════════════════════════════════

export interface QUBOPayload {
  matrix: number[][];
  offset: number;
  variable_names: string[];
  problem_name: string;
  metadata?: Record<string, any>;
}

export interface ProblemBuildRequest {
  problem_type: "knapsack" | "portfolio" | "facility_location" | "resource_allocation" | string;
  parameters?: Record<string, any>;
}

export interface ProblemBuildResponse {
  problem_type: string;
  qubo: QUBOPayload;
  num_variables: number;
  variable_names: string[];
  linear_coefficients: Record<string, number>;
  quadratic_interactions: Array<{
    var1: string;
    var2: string;
    index1: number;
    index2: number;
    coupling: number;
  }>;
  milp_summary?: Record<string, any>;
}

export interface QUBOValidateResponse {
  is_valid: boolean;
  num_variables: number;
  is_symmetric: boolean;
  is_finite: boolean;
  condition_number?: number;
  min_eigenvalue?: number;
  max_eigenvalue?: number;
  dynamic_range_db?: number;
  warnings: string[];
}

export interface IsingConvertResponse {
  num_spins: number;
  h_linear: number[];
  J_quadratic: number[][];
  offset: number;
  variable_names: string[];
  pauli_terms: Array<{ pauli: string; coefficient: number }>;
  verified_equivalent: boolean;
}

export interface SolveClassicalRequest {
  qubo: QUBOPayload;
  solver: "milp" | "brute_force" | "greedy" | "simulated_annealing";
  seed?: number;
}

export interface ClassicalSolutionResponse {
  solver_name: string;
  status: string;
  optimal_bitstring: string;
  optimal_vector: number[];
  objective_value: number;
  solve_time_ms: number;
  iterations: number;
  optimality_gap?: number;
  extra_metadata?: Record<string, any>;
}

export interface SolveQAOARequest {
  qubo: QUBOPayload;
  depth_p: number;
  shots: number;
  optimizer_name: string;
  strategy: string;
  maxiter: number;
  seed?: number;
}

export interface QAOAIterationPoint {
  iteration: number;
  energy: number;
  gammas: number[];
  betas: number[];
}

export interface MeasurementItem {
  bitstring: string;
  counts: number;
  probability: number;
  energy: number;
  is_ground_state: boolean;
}

export interface QAOASolutionResponse {
  status: string;
  success: boolean;
  depth_p: number;
  shots: number;
  optimizer_name: string;
  iterations: number;
  optimal_gammas: number[];
  optimal_betas: number[];
  optimal_bitstring: string;
  optimal_vector: number[];
  best_sampled_bitstring?: string;
  most_frequent_bitstring?: string;
  best_sampled_energy: number;
  most_frequent_energy?: number;
  expected_energy: number;
  ground_state_probability: number;
  is_verified_ground_state?: boolean;
  approximation_ratio?: number;
  solve_time_ms: number;
  circuit_metadata: Record<string, any>;
  trajectory: QAOAIterationPoint[];
  top_measurements: MeasurementItem[];
  hardware_disclaimer: string;
}

export interface SolveHybridRequest {
  qubo: QUBOPayload;
  depth_p: number;
  shots: number;
  seed?: number;
}

export interface HybridOptimizationResponse {
  problem_name: string;
  num_variables: number;
  variable_names: string[];
  classical_solution: {
    solver: string;
    bitstring: string;
    vector: number[];
    objective_value: number;
    solve_time_ms: number;
    status: string;
  };
  quantum_solution: {
    solver: string;
    bitstring: string;
    vector: number[];
    best_sampled_energy: number;
    expected_energy: number;
    ground_state_probability: number;
    solve_time_ms: number;
    circuit_metadata: Record<string, any>;
    trajectory: QAOAIterationPoint[];
    top_measurements: MeasurementItem[];
  };
  consensus_reached: boolean;
  optimality_gap_pct: number;
  approximation_ratio: number;
  total_execution_time_ms: number;
  hardware_disclaimer: string;
}

export interface BenchmarkRequest {
  qubo?: QUBOPayload;
  problem_preset?: "portfolio_pune" | "knapsack_infra" | "facility_pune";
  run_qaoa_p2?: boolean;
  shots?: number;
  maxiter?: number;
  seed?: number;
}

export interface BenchmarkSolverEntry {
  solver_name: string;
  is_quantum: boolean;
  status: string;
  optimal_bitstring: string;
  best_bitstring?: string;
  energy: number;
  bitstring_evaluated_energy?: number;
  absolute_optimality_gap?: number;
  optimality_gap_pct: number;
  approximation_ratio: number;
  solve_time_ms: number;
  iterations: number;
  feasibility_status: string;
  hardware_note: string;
  metadata?: Record<string, any>;
}

export interface BenchmarkResponse {
  problem_name: string;
  num_variables: number;
  exact_ground_energy: number;
  exact_ground_bitstring: string;
  solvers: BenchmarkSolverEntry[];
  summary_findings: string[];
  total_benchmark_time_ms: number;
  scientific_disclaimer: string;
}

export interface OptimizationHealthResponse {
  status: string;
  qiskit_version: string;
  qiskit_aer_version: string;
  scipy_version: string;
  numpy_version: string;
  supported_solvers: string[];
  supported_problem_types: string[];
  simulation_backend: string;
  hardware_disclaimer: string;
}

export async function getOptimizationHealth(): Promise<OptimizationHealthResponse> {
  const { data } = await api.get<OptimizationHealthResponse>("/optimization/health");
  return data;
}

export async function buildOptimizationProblem(
  params: ProblemBuildRequest
): Promise<ProblemBuildResponse> {
  const { data } = await api.post<ProblemBuildResponse>("/optimization/problems/build", params);
  return data;
}

export async function validateQUBO(qubo: QUBOPayload): Promise<QUBOValidateResponse> {
  const { data } = await api.post<QUBOValidateResponse>("/optimization/qubo/validate", qubo);
  return data;
}

export async function convertQUBOToIsing(qubo: QUBOPayload): Promise<IsingConvertResponse> {
  const { data } = await api.post<IsingConvertResponse>("/optimization/qubo/convert", qubo);
  return data;
}

export async function solveClassicalOptimization(
  req: SolveClassicalRequest
): Promise<ClassicalSolutionResponse> {
  const { data } = await api.post<ClassicalSolutionResponse>("/optimization/solve/classical", req);
  return data;
}

export async function solveQAOAOptimization(
  req: SolveQAOARequest
): Promise<QAOASolutionResponse> {
  const { data } = await api.post<QAOASolutionResponse>("/optimization/solve/qaoa", req);
  return data;
}

export async function solveHybridOptimization(
  req: SolveHybridRequest
): Promise<HybridOptimizationResponse> {
  const { data } = await api.post<HybridOptimizationResponse>("/optimization/solve/hybrid", req);
  return data;
}

export async function runOptimizationBenchmark(
  req: BenchmarkRequest
): Promise<BenchmarkResponse> {
  const { data } = await api.post<BenchmarkResponse>("/optimization/benchmark", req);
  return data;
}

// ==========================================
// Phase 05.2 - Variational Quantum Classifier (VQC)
// ==========================================

export interface VQCHealthResponse {
  status: string;
  qiskit_version: string;
  qiskit_aer_version: string;
  scipy_version: string;
  sklearn_version: string;
  supported_ansatzes: string[];
  supported_optimizers: string[];
  supported_encoders: string[];
  supported_datasets: string[];
  simulation_backend: string;
  hardware_disclaimer: string;
}

export interface AnsatzItemSchema {
  identifier: string;
  name: string;
  description: string;
  parameter_scaling: string;
  entanglement_options: string[];
}

export interface AnsatzListResponse {
  ansatzes: AnsatzItemSchema[];
}

export interface CircuitBuildRequest {
  num_qubits?: number;
  ansatz_type?: string;
  num_layers?: number;
  rotation_gates?: string[];
  entanglement?: string;
  sample_features?: number[];
  encoder_name?: string;
}

export interface CircuitBuildResponse {
  num_qubits: number;
  num_parameters: number;
  circuit_depth: number;
  total_gates: number;
  single_qubit_gates: number;
  two_qubit_gates: number;
  gate_breakdown: Record<string, number>;
  ansatz_type: string;
  encoder_name: string;
}

export interface ConfusionMatrixData {
  tn: number;
  fp: number;
  fn: number;
  tp: number;
}

export interface ClassificationMetricsData {
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
  confusion_matrix: ConfusionMatrixData;
}

export interface TrainingIterationRecord {
  iteration: number;
  train_loss: number;
  val_loss?: number | null;
  train_accuracy: number;
  val_accuracy?: number | null;
  gradient_norm?: number | null;
  step_time_ms?: number | null;
}

export interface VQCTrainRequest {
  dataset_name: string;
  n_samples?: number;
  encoder_name?: string;
  ansatz_type?: string;
  num_layers?: number;
  optimizer?: string;
  max_iter?: number;
  learning_rate?: number;
  loss_function?: string;
  seed?: number;
}

export interface VQCTrainResponse {
  success: boolean;
  status: string;
  experiment_id: string;
  dataset_name: string;
  provenance_tier: string;
  num_qubits: number;
  num_parameters: number;
  iterations: number;
  final_train_loss: number;
  final_val_loss?: number | null;
  test_metrics: ClassificationMetricsData;
  weights: number[];
  training_time_ms: float_number;
  quantum_circuit_evaluations: number;
  history: TrainingIterationRecord[];
  hardware_disclaimer: string;
}

type float_number = number;

export interface VQCPredictRequest {
  features: number[][];
  weights: number[];
  encoder_name?: string;
  ansatz_type?: string;
  num_layers?: number;
  threshold?: number;
}

export interface VQCPredictResponse {
  predictions: number[];
  probabilities: number[][];
  num_samples: number;
  inference_time_ms: number;
}

export interface BenchmarkModelEntry {
  model_name: string;
  is_quantum: boolean;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
  confusion_matrix: ConfusionMatrixData;
  training_time_ms: number;
  inference_latency_ms: number;
  num_parameters: number;
  circuit_depth?: number | null;
  hardware_note: string;
}

export interface VQCBenchmarkRequest {
  dataset_name: string;
  n_samples?: number;
  encoder_name?: string;
  ansatz_type?: string;
  num_layers?: number;
  max_iter?: number;
  seed?: number;
}

export interface VQCBenchmarkResponse {
  dataset_name: string;
  provenance_tier: string;
  num_features: number;
  train_samples: number;
  test_samples: number;
  models: BenchmarkModelEntry[];
  vqc_training_history: Array<Record<string, unknown>>;
  summary_findings: string[];
  scientific_disclaimer: string;
}

export interface VQCExperimentRecord {
  experiment_id: string;
  created_at: string;
  dataset_name: string;
  ansatz_type: string;
  optimizer: string;
  test_accuracy: number;
  training_time_ms: number;
  status: string;
}

export async function getVQCHealth(): Promise<VQCHealthResponse> {
  const { data } = await api.get<VQCHealthResponse>("/qml/vqc/health");
  return data;
}

export async function getVQCAnsatzList(): Promise<AnsatzListResponse> {
  const { data } = await api.get<AnsatzListResponse>("/qml/vqc/ansatz/list");
  return data;
}

export async function buildVQCCircuit(
  req: CircuitBuildRequest
): Promise<CircuitBuildResponse> {
  const { data } = await api.post<CircuitBuildResponse>("/qml/vqc/circuit/build", req);
  return data;
}

export async function trainVQCModel(
  req: VQCTrainRequest
): Promise<VQCTrainResponse> {
  const { data } = await api.post<VQCTrainResponse>("/qml/vqc/model/train", req);
  return data;
}

export async function predictVQCModel(
  req: VQCPredictRequest
): Promise<VQCPredictResponse> {
  const { data } = await api.post<VQCPredictResponse>("/qml/vqc/model/predict", req);
  return data;
}

export async function runVQCBenchmark(
  req: VQCBenchmarkRequest
): Promise<VQCBenchmarkResponse> {
  const { data } = await api.post<VQCBenchmarkResponse>("/qml/vqc/benchmark/run", req);
  return data;
}

export async function getVQCExperiments(): Promise<{ total_experiments: number; experiments: VQCExperimentRecord[] }> {
  const { data } = await api.get<{ total_experiments: number; experiments: VQCExperimentRecord[] }>("/qml/vqc/experiments");
  return data;
}

// ==========================================
// Phase 05.3 - Quantum Neural Network (QNN)
// ==========================================

export interface QNNHealthResponse {
  status: string;
  qiskit_version: string;
  qiskit_aer_version: string;
  scipy_version: string;
  sklearn_version: string;
  supported_tasks: string[];
  supported_layer_types: string[];
  supported_optimizers: string[];
  supported_observables: string[];
  supported_datasets: string[];
  simulation_backend: string;
  hardware_disclaimer: string;
}

export interface QNNLayerItem {
  layer_type: string;
  description: string;
  trainable_parameters_per_layer: string;
  entanglement_supported: string[];
  default_rotations: string[];
  hardware_efficiency_score: number;
}

export interface QNNArchitectureListResponse {
  available_layers: QNNLayerItem[];
  supported_tasks: string[];
  supported_activations: string[];
  max_qubits_interactive: number;
  hard_qubit_limit: number;
}

export interface QNNObservableItem {
  name: string;
  formula: string;
  eigenvalues: number[];
  description: string;
}

export interface QNNObservableListResponse {
  single_qubit_observables: QNNObservableItem[];
  multi_qubit_strings: QNNObservableItem[];
  measurement_modes: string[];
}

export interface QNNCircuitBuildRequest {
  num_qubits: number;
  input_dim: number;
  encoding_type?: string;
  quantum_layers?: Array<{
    layer_type: string;
    num_layers: number;
    rotation_gates: string[];
    entanglement: string;
  }>;
  observables?: string[];
  sample_input?: number[];
}

export interface QNNCircuitBuildResponse {
  num_qubits: number;
  circuit_depth: number;
  gate_count: number;
  two_qubit_gates: number;
  trainable_quantum_parameters: number;
  classical_parameters: number;
  total_trainable_parameters: number;
  observables: string[];
  circuit_text_diagram: string;
  qasm_preview?: string;
}

export interface QNNIterationRecord {
  iteration: number;
  train_loss: number;
  val_loss?: number | null;
  train_metric: number;
  val_metric?: number | null;
  elapsed_ms: number;
}

export interface QNNTrainRequest {
  task_type: string;
  dataset_name: string;
  num_samples?: number;
  noise?: number;
  num_qubits?: number;
  quantum_layer_type?: string;
  num_layers?: number;
  rotation_gates?: string[];
  entanglement?: string;
  observables?: string[];
  shots?: number | null;
  optimizer?: string;
  max_iter?: number;
  learning_rate?: number;
  batch_size?: number | null;
  early_stopping?: boolean;
  patience?: number;
  gradient_method?: string;
  test_split?: number;
  seed?: number;
}

export interface QNNTrainResponse {
  experiment_id: string;
  success: boolean;
  status: string;
  task_type: string;
  dataset_name: string;
  dataset_provenance: string;
  total_iterations: number;
  final_train_loss: number;
  final_val_loss?: number | null;
  final_train_metric: number;
  final_val_metric?: number | null;
  metric_name: string;
  quantum_evaluations: number;
  total_training_time_ms: number;
  best_weights: number[];
  history: QNNIterationRecord[];
  metrics_summary: Record<string, unknown>;
  confusion_matrix?: number[][] | null;
}

export interface QNNPredictRequest {
  task_type: string;
  features: number[][];
  weights?: number[];
  num_qubits?: number;
  quantum_layer_type?: string;
  num_layers?: number;
  observables?: string[];
  shots?: number | null;
}

export interface QNNPredictResponse {
  predictions: any[];
  probabilities?: number[][] | null;
  expectation_values: number[][];
  inference_time_ms: number;
}

export interface QNNBenchmarkModelEntry {
  model_name: string;
  model_family: string;
  primary_metric: number;
  primary_metric_name: string;
  loss: number;
  additional_metrics: Record<string, number>;
  training_time_ms: number;
  inference_time_ms: number;
}

export interface QNNBenchmarkRequest {
  task_type: string;
  dataset_name: string;
  num_samples?: number;
  noise?: number;
  num_qubits?: number;
  num_layers?: number;
  quantum_layer_type?: string;
  observables?: string[];
  qnn_max_iter?: number;
  seed?: number;
}

export interface QNNBenchmarkResponse {
  task_type: string;
  dataset_name: string;
  dataset_provenance: string;
  sample_count: number;
  feature_count: number;
  test_split: number;
  models: QNNBenchmarkModelEntry[];
  comparison_summary: string;
  hardware_disclaimer: string;
}

export async function getQNNHealth(): Promise<QNNHealthResponse> {
  const { data } = await api.get<QNNHealthResponse>("/qml/qnn/health");
  return data;
}

export async function getQNNArchitectures(): Promise<QNNArchitectureListResponse> {
  const { data } = await api.get<QNNArchitectureListResponse>("/qml/qnn/architectures");
  return data;
}

export async function getQNNObservables(): Promise<QNNObservableListResponse> {
  const { data } = await api.get<QNNObservableListResponse>("/qml/qnn/observables");
  return data;
}

export async function buildQNNCircuit(
  req: QNNCircuitBuildRequest
): Promise<QNNCircuitBuildResponse> {
  const { data } = await api.post<QNNCircuitBuildResponse>("/qml/qnn/circuit/build", req);
  return data;
}

export async function trainQNNModel(
  req: QNNTrainRequest
): Promise<QNNTrainResponse> {
  const { data } = await api.post<QNNTrainResponse>("/qml/qnn/model/train", req);
  return data;
}

export async function predictQNNModel(
  req: QNNPredictRequest
): Promise<QNNPredictResponse> {
  const { data } = await api.post<QNNPredictResponse>("/qml/qnn/model/predict", req);
  return data;
}

export async function runQNNBenchmark(
  req: QNNBenchmarkRequest
): Promise<QNNBenchmarkResponse> {
  const { data } = await api.post<QNNBenchmarkResponse>("/qml/qnn/benchmark/run", req);
  return data;
}

export async function getQNNExperiments(): Promise<{ experiments: any[] }> {
  const { data } = await api.get<{ experiments: any[] }>("/qml/qnn/experiments");
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 05.4 — QUANTUM KERNEL METHODS & QSVM TYPES & CLIENT
// ═══════════════════════════════════════════════════════════════════════════════

export interface KernelHealthResponse {
  status: string;
  qiskit_version: string;
  qiskit_aer_version: string;
  scipy_version: string;
  sklearn_version: string;
  supported_feature_maps: string[];
  supported_modes: string[];
  supported_datasets: string[];
  max_interactive_samples: number;
  hard_samples_limit: number;
  simulation_backend: string;
  hardware_disclaimer: string;
}

export interface FeatureMapItemSchema {
  map_type: string;
  name: string;
  description: string;
  entanglement_supported: string[];
  formula: string;
  depth_scaling: string;
  parameter_assignment: string;
}

export interface FeatureMapCatalogResponse {
  available_feature_maps: FeatureMapItemSchema[];
  supported_modes: string[];
  max_qubits_interactive: number;
  hard_qubit_limit: number;
}

export interface FeatureMapBuildRequest {
  map_type?: string;
  num_qubits?: number;
  repetitions?: number;
  entanglement?: string;
  alpha?: number;
  sample_input?: number[] | null;
}

export interface FeatureMapBuildResponse {
  map_type: string;
  num_qubits: number;
  repetitions: number;
  circuit_depth: number;
  total_gates: number;
  two_qubit_gates: number;
  input_dimension: number;
  circuit_text_diagram: string;
}

export interface PairwiseFidelityRequest {
  x1: number[];
  x2: number[];
  map_type?: string;
  num_qubits?: number;
  repetitions?: number;
  entanglement?: string;
  shots?: number | null;
  seed?: number;
}

export interface PairwiseFidelityResponse {
  fidelity: number;
  mode_used: string;
  statevector_fidelity?: number | null;
  shots_fidelity?: number | null;
  shots_discrepancy?: number | null;
  zero_state_counts?: number | null;
  total_shots?: number | null;
  computation_time_ms: number;
}

export interface KernelValidationResultSchema {
  is_valid: boolean;
  is_symmetric: boolean;
  symmetry_error: number;
  diagonal_min: number;
  diagonal_max: number;
  diagonal_valid: boolean;
  is_psd: boolean;
  min_eigenvalue: number;
  max_eigenvalue: number;
  condition_number?: number | null;
  correction_applied: boolean;
  min_eigenvalue_after_correction?: number | null;
  warnings: string[];
}

export interface KernelMatrixRequest {
  features: number[][];
  map_type?: string;
  num_qubits?: number;
  repetitions?: number;
  entanglement?: string;
  mode?: string;
  shots?: number | null;
  seed?: number;
}

export interface KernelMatrixResponse {
  matrix_shape: number[];
  mode: string;
  matrix_preview: number[][];
  full_matrix?: number[][] | null;
  validation: KernelValidationResultSchema;
  unique_pairs_computed: number;
  circuit_evaluations: number;
  computation_time_ms: number;
}

export interface QSVMTrainRequest {
  dataset_name: string;
  num_samples?: number;
  noise?: number;
  map_type?: string;
  num_qubits?: number;
  repetitions?: number;
  entanglement?: string;
  mode?: string;
  shots?: number | null;
  C?: number;
  test_split?: number;
  regularize_kernel?: boolean;
  seed?: number;
}

export interface QSVMTrainResponse {
  experiment_id: string;
  success: boolean;
  dataset_name: string;
  dataset_provenance: string;
  task_type: string;
  num_classes: number;
  train_samples: number;
  test_samples: number;
  num_support_vectors: number;
  support_vector_ratio: number;
  train_accuracy: number;
  test_accuracy: number;
  kernel_build_time_ms: number;
  training_time_ms: number;
  total_time_ms: number;
  kernel_validation: KernelValidationResultSchema;
  confusion_matrix?: number[][] | null;
  classification_report: Record<string, any>;
}

export interface QSVMPredictRequest {
  features: number[][];
  map_type?: string;
  num_qubits?: number;
  repetitions?: number;
  entanglement?: string;
  mode?: string;
  shots?: number | null;
}

export interface QSVMPredictResponse {
  predictions: number[];
  decision_scores?: number[][] | null;
  inference_time_ms: number;
}

export interface KernelBenchmarkModelEntry {
  model_name: string;
  model_family: string;
  kernel_type: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc?: number | null;
  training_time_ms: number;
  inference_time_ms: number;
}

export interface KernelBenchmarkRequest {
  dataset_name: string;
  num_samples?: number;
  noise?: number;
  map_type?: string;
  num_qubits?: number;
  repetitions?: number;
  entanglement?: string;
  mode?: string;
  shots?: number | null;
  C?: number;
  seed?: number;
}

export interface KernelBenchmarkResponse {
  dataset_name: string;
  dataset_provenance: string;
  sample_count: number;
  feature_count: number;
  test_split: number;
  models: KernelBenchmarkModelEntry[];
  kernel_alignment?: number | null;
  comparison_summary: string;
  hardware_disclaimer: string;
}

export interface KernelExperimentSummary {
  experiment_id: string;
  timestamp: number;
  dataset_name: string;
  dataset_provenance: string;
  feature_map_type: string;
  test_accuracy: number;
  num_support_vectors: number;
}

// ── Kernel Methods API Functions ──────────────────────────────────────────────

export async function getKernelHealth(): Promise<KernelHealthResponse> {
  const { data } = await api.get<KernelHealthResponse>("/qml/kernels/health");
  return data;
}

export async function getFeatureMaps(): Promise<FeatureMapCatalogResponse> {
  const { data } = await api.get<FeatureMapCatalogResponse>("/qml/kernels/feature-maps");
  return data;
}

export async function buildFeatureMap(req: FeatureMapBuildRequest): Promise<FeatureMapBuildResponse> {
  const { data } = await api.post<FeatureMapBuildResponse>("/qml/kernels/feature-map/build", req);
  return data;
}

export async function computePairwiseFidelity(req: PairwiseFidelityRequest): Promise<PairwiseFidelityResponse> {
  const { data } = await api.post<PairwiseFidelityResponse>("/qml/kernels/kernel/compute", req);
  return data;
}

export async function computeKernelMatrix(req: KernelMatrixRequest): Promise<KernelMatrixResponse> {
  const { data } = await api.post<KernelMatrixResponse>("/qml/kernels/kernel/matrix", req);
  return data;
}

export async function validateKernelMatrix(matrix: number[][], tolerance: number = 1e-5): Promise<KernelValidationResultSchema> {
  const { data } = await api.post<KernelValidationResultSchema>("/qml/kernels/kernel/validate", { matrix, tolerance });
  return data;
}

export async function trainQSVM(req: QSVMTrainRequest): Promise<QSVMTrainResponse> {
  const { data } = await api.post<QSVMTrainResponse>("/qml/kernels/qsvm/train", req);
  return data;
}

export async function predictQSVM(req: QSVMPredictRequest): Promise<QSVMPredictResponse> {
  const { data } = await api.post<QSVMPredictResponse>("/qml/kernels/qsvm/predict", req);
  return data;
}

export async function runKernelBenchmark(req: KernelBenchmarkRequest): Promise<KernelBenchmarkResponse> {
  const { data } = await api.post<KernelBenchmarkResponse>("/qml/kernels/benchmark/run", req);
  return data;
}

export async function getKernelExperiments(limit: number = 20): Promise<KernelExperimentSummary[]> {
  const { data } = await api.get<KernelExperimentSummary[]>(`/qml/kernels/experiments?limit=${limit}`);
  return data;
}

export async function getKernelExperimentDetail(experimentId: string): Promise<Record<string, any>> {
  const { data } = await api.get<Record<string, any>>(`/qml/kernels/experiments/${experimentId}`);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 05.5 — ADVANCED HYBRID QUANTUM LEARNING FRAMEWORK TYPES & CLIENT
// ═══════════════════════════════════════════════════════════════════════════════

export interface HybridHealthResponse {
  status: string;
  qiskit_version: string;
  qiskit_aer_version: string;
  scipy_version: string;
  sklearn_version: string;
  supported_architectures: string[];
  supported_optimizers: string[];
  supported_tasks: string[];
  max_interactive_qubits: number;
  hard_qubit_limit: number;
  simulation_backend: string;
  hardware_disclaimer: string;
}

export interface ArchitectureCatalogItem {
  architecture_id: string;
  name: string;
  description: string;
  mathematical_pipeline: string;
  supported_tasks: string[];
  trainable_parameters: string;
  downstream_options?: string[] | null;
}

export interface ArchitectureCatalogResponse {
  available_architectures: ArchitectureCatalogItem[];
  supported_classical_layers: string[];
  supported_quantum_layers: string[];
  supported_activations: string[];
  supported_observables: string[];
}

export interface ClassicalLayerSpec {
  layer_type?: string;
  in_features?: number;
  out_features?: number;
  activation?: string;
  dropout_rate?: number;
  use_bias?: boolean;
  preprocessing_method?: string | null;
}

export interface QuantumLayerSpec {
  component_type?: string;
  layer_type?: string;
  num_qubits?: number;
  num_layers?: number;
  rotation_gates?: string[];
  entanglement?: string;
  encoding_type?: string;
  observables?: string[];
  shots?: number | null;
  trainable?: boolean;
}

export interface PipelineStageSpec {
  stage_id: string;
  stage_type: string;
  classical_config?: ClassicalLayerSpec | null;
  quantum_config?: QuantumLayerSpec | null;
}

export interface HybridPipelineValidateRequest {
  architecture_type?: string;
  task_type?: string;
  input_dim?: number;
  output_dim?: number;
  stages?: PipelineStageSpec[];
}

export interface HybridPipelineValidateResponse {
  is_valid: boolean;
  architecture_type: string;
  task_type: string;
  total_stages: number;
  dimensional_flow: string[];
  errors: string[];
  warnings: string[];
}

export interface ResourceEstimateRequest {
  architecture_type?: string;
  input_dim?: number;
  output_dim?: number;
  stages?: PipelineStageSpec[];
  sample_count?: number;
  max_iter?: number;
  shots?: number | null;
}

export interface ResourceEstimateResponse {
  num_qubits: number;
  circuit_depth: number;
  total_quantum_gates: number;
  two_qubit_gates: number;
  trainable_quantum_parameters: number;
  classical_parameters: number;
  total_trainable_parameters: number;
  circuit_evaluations_per_epoch: number;
  total_estimated_circuit_evaluations: number;
  estimated_memory_mb: number;
  simulation_complexity_level: string;
  warnings: string[];
  recommendations: string[];
}

export interface HybridTrainingIterationRecord {
  iteration: number;
  train_loss: number;
  val_loss?: number | null;
  train_metric: number;
  val_metric?: number | null;
  elapsed_ms: number;
}

export interface HybridTrainRequest {
  architecture_type: string;
  task_type?: string;
  dataset_name: string;
  num_samples?: number;
  noise?: number;
  input_dim?: number;
  output_dim?: number;
  stages?: PipelineStageSpec[] | null;
  classical_downstream_model?: string | null;
  optimizer?: string;
  learning_rate?: number;
  max_iter?: number;
  batch_size?: number | null;
  shots?: number | null;
  early_stopping?: boolean;
  patience?: number;
  test_split?: number;
  seed?: number;
}

export interface HybridTrainResponse {
  experiment_id: string;
  success: boolean;
  status: string;
  architecture_type: string;
  task_type: string;
  dataset_name: string;
  dataset_provenance: string;
  train_samples: number;
  test_samples: number;
  total_iterations: number;
  final_train_loss: number;
  final_val_loss?: number | null;
  final_train_metric: number;
  final_test_metric: number;
  metric_name: string;
  quantum_evaluations_count: number;
  total_training_time_ms: number;
  quantum_parameters_count: number;
  classical_parameters_count: number;
  history: HybridTrainingIterationRecord[];
  confusion_matrix?: number[][] | null;
  classification_report?: Record<string, any> | null;
  regression_metrics?: Record<string, number> | null;
}

export interface HybridPredictRequest {
  features: number[][];
  experiment_id?: string | null;
  architecture_type?: string | null;
}

export interface HybridPredictResponse {
  predictions: any[];
  probabilities?: number[][] | null;
  extracted_quantum_features?: number[][] | null;
  inference_time_ms: number;
}

export interface TransferLearningRequest {
  source_dataset?: string;
  target_dataset?: string;
  num_samples?: number;
  freeze_quantum_layers?: boolean;
  fine_tune_layers?: number[];
  downstream_classifier?: string;
  fine_tune_iterations?: number;
  seed?: number;
}

export interface TransferLearningResponse {
  experiment_id: string;
  source_dataset: string;
  source_provenance: string;
  target_dataset: string;
  target_provenance: string;
  downstream_classifier: string;
  quantum_parameters_frozen: number;
  quantum_parameters_fine_tuned: number;
  target_train_accuracy: number;
  target_test_accuracy: number;
  baseline_scratch_accuracy: number;
  pure_classical_accuracy: number;
  transfer_advantage_delta: number;
  scientific_summary: string;
  execution_time_ms: number;
}

export interface HybridBenchmarkModelEntry {
  model_name: string;
  model_family: string;
  primary_metric_name: string;
  primary_metric_value: number;
  loss?: number | null;
  f1_score?: number | null;
  roc_auc?: number | null;
  r2_score?: number | null;
  qubits_used: number;
  circuit_depth: number;
  parameter_count: number;
  training_time_ms: number;
  inference_time_ms: number;
  circuit_evaluations: number;
}

export interface HybridBenchmarkRequest {
  dataset_name?: string;
  task_type?: string;
  num_samples?: number;
  noise?: number;
  include_classical?: boolean;
  include_prior_quantum?: boolean;
  include_hybrid?: boolean;
  num_qubits?: number;
  seed?: number;
}

export interface HybridBenchmarkResponse {
  dataset_name: string;
  dataset_provenance: string;
  task_type: string;
  sample_count: number;
  feature_count: number;
  test_split: number;
  models: HybridBenchmarkModelEntry[];
  best_model_name: string;
  best_model_family: string;
  scientific_summary: string;
  hardware_disclaimer: string;
}

export interface HybridExperimentSummary {
  experiment_id: string;
  timestamp: number;
  architecture_type: string;
  task_type: string;
  dataset_name: string;
  dataset_provenance: string;
  test_metric: number;
  metric_name: string;
  total_time_ms: number;
}

// ── Hybrid Learning API Client Functions ─────────────────────────────────────

export async function getHybridHealth(): Promise<HybridHealthResponse> {
  const { data } = await api.get<HybridHealthResponse>("/qml/hybrid/health");
  return data;
}

export async function getHybridArchitectures(): Promise<ArchitectureCatalogResponse> {
  const { data } = await api.get<ArchitectureCatalogResponse>("/qml/hybrid/architectures");
  return data;
}

export async function validateHybridPipeline(
  req: HybridPipelineValidateRequest
): Promise<HybridPipelineValidateResponse> {
  const { data } = await api.post<HybridPipelineValidateResponse>("/qml/hybrid/validate", req);
  return data;
}

export async function estimateHybridResources(
  req: ResourceEstimateRequest
): Promise<ResourceEstimateResponse> {
  const { data } = await api.post<ResourceEstimateResponse>("/qml/hybrid/estimate-resources", req);
  return data;
}

export async function trainHybridModel(req: HybridTrainRequest): Promise<HybridTrainResponse> {
  const { data } = await api.post<HybridTrainResponse>("/qml/hybrid/train", req);
  return data;
}

export async function predictHybridModel(req: HybridPredictRequest): Promise<HybridPredictResponse> {
  const { data } = await api.post<HybridPredictResponse>("/qml/hybrid/predict", req);
  return data;
}

export async function runTransferLearning(
  req: TransferLearningRequest
): Promise<TransferLearningResponse> {
  const { data } = await api.post<TransferLearningResponse>("/qml/hybrid/transfer", req);
  return data;
}

export async function runHybridBenchmark(
  req: HybridBenchmarkRequest
): Promise<HybridBenchmarkResponse> {
  const { data } = await api.post<HybridBenchmarkResponse>("/qml/hybrid/benchmark", req);
  return data;
}

export async function getHybridExperiments(limit: number = 20): Promise<HybridExperimentSummary[]> {
  const { data } = await api.get<HybridExperimentSummary[]>(`/qml/hybrid/experiments?limit=${limit}`);
  return data;
}

export async function getHybridExperimentDetail(experimentId: string): Promise<Record<string, any>> {
  const { data } = await api.get<Record<string, any>>(`/qml/hybrid/experiments/${experimentId}`);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 05.6: QUANTUM MACHINE LEARNING SCIENTIFIC RESEARCH & VALIDATION
// ═══════════════════════════════════════════════════════════════════════════════

export interface ResearchHealthResponse {
  status: string;
  qiskit_version: string;
  qiskit_aer_version: string;
  scipy_version: string;
  sklearn_version: string;
  supported_research_modules: string[];
  supported_statistical_tests: string[];
  supported_noise_models: string[];
  disclaimer: string;
}

export interface DistributionSummary {
  mean: number;
  std: number;
  median: number;
  iqr: number;
  min_val: number;
  max_val: number;
  ci_lower_95: number;
  ci_upper_95: number;
  failure_rate: number;
}

export interface MultiSeedRequest {
  seeds?: number[];
  dataset_name?: string;
  sample_count?: number;
  test_split?: number;
  model_family?: string;
  max_iter?: number;
  learning_rate?: number;
  noise?: number;
}

export interface SeedRunRecord {
  seed: number;
  train_metric: number;
  test_metric: number;
  fit_time_ms: number;
  converged: boolean;
  circuit_evaluations: number;
}

export interface MultiSeedResponse {
  experiment_id: string;
  dataset_name: string;
  dataset_provenance: string;
  model_family: string;
  seeds_evaluated: number[];
  runs: SeedRunRecord[];
  train_summary: DistributionSummary;
  test_summary: DistributionSummary;
  scientific_summary: string;
  execution_time_ms: number;
}

export interface CrossValidationRequest {
  n_splits?: number;
  stratified?: boolean;
  dataset_name?: string;
  sample_count?: number;
  model_family?: string;
  seed?: number;
  max_iter?: number;
  learning_rate?: number;
}

export interface FoldMetricRecord {
  fold: number;
  train_size: number;
  val_size: number;
  train_metric: number;
  val_metric: number;
  train_time_ms: number;
  circuit_evaluations: number;
}

export interface CrossValidationResponse {
  experiment_id: string;
  dataset_name: string;
  dataset_provenance: string;
  model_family: string;
  n_splits: number;
  folds: FoldMetricRecord[];
  train_distribution: DistributionSummary;
  val_distribution: DistributionSummary;
  data_leakage_prevented: boolean;
  scientific_summary: string;
}

export interface StatisticalComparisonRequest {
  model_a?: string;
  model_b?: string;
  dataset_name?: string;
  sample_count?: number;
  n_evaluations?: number;
  test_type?: string;
  correction?: string;
  confidence_level?: number;
  base_seed?: number;
}

export interface ComparisonTestResult {
  metric_name: string;
  model_a_mean: number;
  model_b_mean: number;
  mean_difference: number;
  test_type: string;
  test_statistic: number;
  p_value: number;
  significant_at_alpha: boolean;
  alpha: number;
  effect_size_name: string;
  effect_size_value: number;
  confidence_interval: number[];
  sample_size_warning?: string | null;
}

export interface StatisticalComparisonResponse {
  experiment_id: string;
  dataset_name: string;
  dataset_provenance: string;
  model_a: string;
  model_b: string;
  n_samples: number;
  results: ComparisonTestResult[];
  scientific_interpretation: string;
}

export interface KernelConcentrationRequest {
  qubit_range?: number[];
  feature_maps?: string[];
  reps_range?: number[];
  dataset_name?: string;
  sample_count?: number;
  seed?: number;
}

export interface KernelScalePoint {
  qubits: number;
  depth: number;
  feature_map: string;
  off_diagonal_mean: number;
  off_diagonal_variance: number;
  effective_rank: number;
  condition_number: number;
  frobenius_norm: number;
  is_concentrated: boolean;
}

export interface KernelConcentrationResponse {
  experiment_id: string;
  dataset_name: string;
  provenance: string;
  sample_count: number;
  measurements: KernelScalePoint[];
  concentration_scaling_analysis: string;
  risk_level: string;
}

export interface BarrenPlateauRequest {
  qubit_range?: number[];
  depth_range?: number[];
  ansatz_types?: string[];
  num_parameter_samples?: number;
  num_data_samples?: number;
  seed?: number;
}

export interface GradientVariancePoint {
  ansatz: string;
  qubits: number;
  depth: number;
  parameter_count: number;
  mean_gradient_magnitude: number;
  gradient_variance: number;
  log_variance: number;
  gradient_norm_max: number;
  gradient_norm_min: number;
  is_vanishing: boolean;
}

export interface BarrenPlateauResponse {
  experiment_id: string;
  data_points: GradientVariancePoint[];
  theoretical_slope: number;
  observed_slope: number;
  trainability_assessment: string;
  barren_plateau_risk: string;
}

export interface NoiseAnalysisRequest {
  noise_types?: string[];
  noise_strengths?: number[];
  shot_counts?: number[];
  dataset_name?: string;
  sample_count?: number;
  seed?: number;
}

export interface NoiseDegradationPoint {
  noise_type: string;
  noise_strength: number;
  shot_count: number;
  test_accuracy: number;
  accuracy_degradation: number;
  kernel_frobenius_deviation: number;
  observable_bias: number;
}

export interface NoiseAnalysisResponse {
  experiment_id: string;
  dataset_name: string;
  ideal_accuracy: number;
  evaluations: NoiseDegradationPoint[];
  critical_noise_threshold: number;
  robustness_rating: string;
  scientific_summary: string;
}

export interface AblationRequest {
  base_architecture?: string;
  ablation_factor?: string;
  dataset_name?: string;
  sample_count?: number;
  seed?: number;
  max_iter?: number;
}

export interface AblationVariantResult {
  variant_name: string;
  factor_value: string;
  train_metric: number;
  test_metric: number;
  delta_from_baseline: number;
  training_time_ms: number;
  circuit_evaluations: number;
}

export interface AblationResponse {
  experiment_id: string;
  base_architecture: string;
  ablation_factor: string;
  dataset_name: string;
  baseline_metric: number;
  variants: AblationVariantResult[];
  component_importance_verdict: string;
}

export interface LearningCurveRequest {
  dataset_fractions?: number[];
  model_families?: string[];
  dataset_name?: string;
  max_samples?: number;
  n_seeds?: number;
  base_seed?: number;
}

export interface LearningCurveFractionPoint {
  model_family: string;
  fraction: number;
  train_samples: number;
  train_score_mean: number;
  train_score_std: number;
  val_score_mean: number;
  val_score_std: number;
  fit_time_ms: number;
}

export interface LearningCurveResponse {
  experiment_id: string;
  dataset_name: string;
  dataset_provenance: string;
  points: LearningCurveFractionPoint[];
  data_efficiency_rankings: Record<string, any>[];
  generalization_gap_analysis: string;
}

export interface ResourceAnalysisRequest {
  model_families?: string[];
  sample_counts?: number[];
  num_qubits?: number;
  num_layers?: number;
}

export interface ResourcePoint {
  model_family: string;
  sample_count: number;
  measured_fit_time_ms: number;
  measured_inference_time_ms: number;
  circuit_evaluations: number;
  qubits_allocated: number;
  circuit_depth: number;
  total_gates: number;
  two_qubit_gates: number;
  parameter_count: number;
  estimated_statevector_bytes: number;
}

export interface ResourceAnalysisResponse {
  experiment_id: string;
  points: ResourcePoint[];
  computational_complexity_summary: string;
  hardware_scaling_disclaimer: string;
}

export interface ResearchReport {
  report_id: string;
  experiment_id: string;
  title: string;
  research_question: string;
  hypothesis: string;
  dataset_name: string;
  dataset_provenance: string;
  sample_count: number;
  feature_count: number;
  model_configurations: Record<string, any>;
  experimental_methodology: string;
  seeds_used: number[];
  simulation_backend: string;
  metrics_summary: Record<string, any>;
  statistical_tests: Record<string, any>;
  computational_resources: Record<string, any>;
  robustness_analysis: Record<string, any>;
  limitations: string[];
  reproducibility_hash: string;
  conclusion: string;
  created_at: string;
}

export interface ResearchExperimentSummary {
  experiment_id: string;
  timestamp: number;
  experiment_type: string;
  dataset_name: string;
  dataset_provenance: string;
  sample_count: number;
  models_evaluated: string[];
  parameters: Record<string, any>;
  metrics: Record<string, any>;
  has_report: boolean;
  reproducibility_hash?: string;
}

// ── Research API Client Functions ──────────────────────────────────────────

export async function fetchResearchHealth(): Promise<ResearchHealthResponse> {
  const { data } = await api.get<ResearchHealthResponse>("/qml/research/health");
  return data;
}

export async function runMultiSeedStudy(
  req: MultiSeedRequest
): Promise<MultiSeedResponse> {
  const { data } = await api.post<MultiSeedResponse>("/qml/research/multi-seed", req);
  return data;
}

export async function runCrossValidationStudy(
  req: CrossValidationRequest
): Promise<CrossValidationResponse> {
  const { data } = await api.post<CrossValidationResponse>("/qml/research/cross-validation", req);
  return data;
}

export async function runStatisticalComparison(
  req: StatisticalComparisonRequest
): Promise<StatisticalComparisonResponse> {
  const { data } = await api.post<StatisticalComparisonResponse>("/qml/research/statistical-comparison", req);
  return data;
}

export async function runKernelConcentrationAnalysis(
  req: KernelConcentrationRequest
): Promise<KernelConcentrationResponse> {
  const { data } = await api.post<KernelConcentrationResponse>("/qml/research/kernel-analysis", req);
  return data;
}

export async function runBarrenPlateauDiagnostics(
  req: BarrenPlateauRequest
): Promise<BarrenPlateauResponse> {
  const { data } = await api.post<BarrenPlateauResponse>("/qml/research/barren-plateau", req);
  return data;
}

export async function runNoiseAnalysis(
  req: NoiseAnalysisRequest
): Promise<NoiseAnalysisResponse> {
  const { data } = await api.post<NoiseAnalysisResponse>("/qml/research/noise-analysis", req);
  return data;
}

export async function runAblationStudy(
  req: AblationRequest
): Promise<AblationResponse> {
  const { data } = await api.post<AblationResponse>("/qml/research/ablation", req);
  return data;
}

export async function runLearningCurves(
  req: LearningCurveRequest
): Promise<LearningCurveResponse> {
  const { data } = await api.post<LearningCurveResponse>("/qml/research/learning-curves", req);
  return data;
}

export async function runResourceAnalysis(
  req: ResourceAnalysisRequest
): Promise<ResourceAnalysisResponse> {
  const { data } = await api.post<ResourceAnalysisResponse>("/qml/research/resource-analysis", req);
  return data;
}

export async function fetchResearchExperiments(
  limit: number = 50
): Promise<ResearchExperimentSummary[]> {
  const { data } = await api.get<ResearchExperimentSummary[]>(`/qml/research/experiments?limit=${limit}`);
  return data;
}

export async function fetchResearchExperimentDetail(
  experimentId: string
): Promise<Record<string, any>> {
  const { data } = await api.get<Record<string, any>>(`/qml/research/experiments/${experimentId}`);
  return data;
}

export async function fetchResearchReport(
  experimentId: string
): Promise<ResearchReport> {
  const { data } = await api.get<ResearchReport>(`/qml/research/reports/${experimentId}`);
  return data;
}

// ==========================================
// Phase 05.7 — Quantum Optimization Scientific Research & Benchmarking
// ==========================================

export interface OptimizationResearchHealth {
  status: string;
  qiskit_version: string;
  qiskit_aer_version: string;
  scipy_version: string;
  supported_problem_types: string[];
  supported_solvers: string[];
  supported_initialization_strategies: string[];
  supported_noise_models: string[];
  disclaimer: string;
}

export interface ScalingStudyRequest {
  problem_type?: string;
  variable_counts?: number[];
  solvers?: string[];
  qaoa_depth?: number;
  shots?: number;
  seed?: number;
}

export interface ScalingDataPoint {
  n_variables: number;
  solver_name: string;
  is_quantum: boolean;
  objective_value: number;
  optimality_gap: number;
  is_feasible: boolean;
  solve_time_ms: number;
  qubits_allocated: number;
  circuit_depth: number;
  two_qubit_gates: number;
  statevector_memory_bytes: number;
}

export interface ScalingStudyResponse {
  experiment_id: string;
  problem_type: string;
  points: ScalingDataPoint[];
  scaling_analysis: string;
  execution_time_ms: number;
}

export interface QAOADepthStudyRequest {
  problem_type?: string;
  n_variables?: number;
  depth_range?: number[];
  strategies?: string[];
  optimizer_name?: string;
  maxiter?: number;
  shots?: number;
  seed?: number;
}

export interface DepthTrajectoryPoint {
  depth_p: number;
  strategy: string;
  best_sampled_energy: number;
  expected_energy: number;
  reference_energy: number;
  approximation_ratio: number;
  feasibility_probability: number;
  ground_state_probability: number;
  iterations: number;
  circuit_evaluations: number;
  circuit_depth: number;
  total_gates: number;
  two_qubit_gates: number;
  solve_time_ms: number;
}

export interface QAOADepthStudyResponse {
  experiment_id: string;
  problem_type: string;
  n_variables: number;
  points: DepthTrajectoryPoint[];
  depth_scaling_analysis: string;
  optimal_depth_recommendation: number;
}

export interface ShotAnalysisRequest {
  problem_type?: string;
  n_variables?: number;
  depth_p?: number;
  shot_counts?: number[];
  seed?: number;
  n_trials_per_shot?: number;
}

export interface ShotEvaluationPoint {
  shot_count: number;
  mean_best_energy: number;
  std_best_energy: number;
  mean_expected_energy: number;
  ground_state_obs_prob: number;
  exact_ground_prob: number;
  feasible_prob: number;
  ci_lower_95: number;
  ci_upper_95: number;
  runtime_ms: number;
}

export interface ShotAnalysisResponse {
  experiment_id: string;
  problem_type: string;
  n_variables: number;
  depth_p: number;
  evaluations: ShotEvaluationPoint[];
  sampling_adequacy_threshold: number;
  scientific_summary: string;
}

export interface PenaltyAnalysisRequest {
  problem_type?: string;
  n_variables?: number;
  penalty_factors?: number[];
  solver?: string;
  qaoa_depth?: number;
  shots?: number;
  seed?: number;
}

export interface PenaltyPoint {
  penalty_factor: number;
  penalized_energy: number;
  unpenalized_business_objective: number;
  is_feasible: boolean;
  constraint_violation: number;
  feasible_probability: number;
  condition_number: number;
  matrix_dynamic_range: number;
}

export interface PenaltyAnalysisResponse {
  experiment_id: string;
  problem_type: string;
  n_variables: number;
  solver: string;
  points: PenaltyPoint[];
  recommended_penalty_range: string;
  penalty_tradeoff_analysis: string;
}

export interface SolverComparisonRequest {
  problem_type?: string;
  n_variables?: number;
  solvers?: string[];
  qaoa_depth?: number;
  shots?: number;
  seed?: number;
  n_seeds?: number;
}

export interface SolverResultRecord {
  solver_name: string;
  is_quantum: boolean;
  best_objective: number;
  mean_objective: number;
  std_objective: number;
  best_bitstring: string;
  verified_energy: number;
  unpenalized_objective: number;
  is_feasible: boolean;
  optimality_gap: number;
  approximation_ratio: number;
  mean_solve_time_ms: number;
  hardware_disclaimer: string;
}

export interface SolverComparisonResponse {
  experiment_id: string;
  problem_type: string;
  n_variables: number;
  ground_truth_energy?: number | null;
  ground_truth_solver?: string | null;
  results: SolverResultRecord[];
  scientific_interpretation: string;
}

export interface SolutionDistributionRequest {
  problem_type?: string;
  n_variables?: number;
  qaoa_depth?: number;
  shots?: number;
  seed?: number;
  top_k?: number;
}

export interface DistributionStateRecord {
  bitstring: string;
  counts: number;
  probability: number;
  penalized_energy: number;
  unpenalized_objective: number;
  is_feasible: boolean;
  is_exact_ground_state: boolean;
}

export interface SolutionDistributionResponse {
  experiment_id: string;
  problem_type: string;
  n_variables: number;
  best_measured_bitstring: string;
  best_measured_energy: number;
  most_frequent_bitstring: string;
  most_frequent_probability: number;
  expected_circuit_energy: number;
  exact_ground_energy?: number | null;
  feasible_probability_mass: number;
  states: DistributionStateRecord[];
  distribution_analysis: string;
}

export interface OptimizationNoiseRequest {
  problem_type?: string;
  n_variables?: number;
  qaoa_depth?: number;
  noise_types?: string[];
  noise_strengths?: number[];
  shots?: number;
  seed?: number;
}

export interface NoiseDegradationRecord {
  noise_type: string;
  noise_strength: number;
  best_sampled_energy: number;
  expected_energy: number;
  ground_state_probability: number;
  ground_state_probability_degradation: number;
  energy_degradation: number;
  feasible_probability: number;
}

export interface OptimizationNoiseResponse {
  experiment_id: string;
  problem_type: string;
  n_variables: number;
  ideal_ground_probability: number;
  ideal_expected_energy: number;
  evaluations: NoiseDegradationRecord[];
  critical_noise_threshold: number;
  robustness_rating: string;
  scientific_summary: string;
}

export interface OptimizationResourceRequest {
  variable_counts?: number[];
  depth_range?: number[];
}

export interface OptimizationResourceRecord {
  n_variables: number;
  depth_p: number;
  qubits_allocated: number;
  qubo_density: number;
  circuit_depth: number;
  single_qubit_gates: number;
  two_qubit_gates: number;
  total_gates: number;
  parameter_count: number;
  statevector_memory_bytes: number;
  theoretical_complexity_warning?: string | null;
}

export interface OptimizationResourceResponse {
  experiment_id: string;
  records: OptimizationResourceRecord[];
  scalability_summary: string;
  disclaimer: string;
}

export interface ComprehensiveOptimizationRunRequest {
  problem_type?: string;
  n_variables?: number;
  qaoa_depth?: number;
  shots?: number;
  solvers?: string[];
  research_question?: string;
  seed?: number;
}

export interface OptimizationResearchReport {
  report_id: string;
  experiment_id: string;
  title: string;
  research_question: string;
  problem_type: string;
  problem_dimensions: number;
  qubo_offset: number;
  dataset_provenance: string;
  solver_configurations: Record<string, any>;
  qaoa_settings: Record<string, any>;
  classical_baseline_settings: Record<string, any>;
  best_sampled_solution: string;
  best_sampled_energy: number;
  expected_energy: number;
  reference_energy: number;
  reference_solver: string;
  feasibility_analysis: Record<string, any>;
  approximation_quality: Record<string, any>;
  runtime_and_resources: Record<string, any>;
  statistical_findings: Record<string, any>;
  noise_and_sampling_findings: Record<string, any>;
  limitations: string[];
  outcome_verdict: string;
  reproducibility_hash: string;
  conclusion: string;
  created_at: string;
}

export interface OptimizationExperimentSummary {
  experiment_id: string;
  timestamp: number;
  experiment_type: string;
  problem_type: string;
  n_variables: number;
  solvers_evaluated: string[];
  best_solver: string;
  best_objective: number;
  is_feasible: boolean;
  has_report: boolean;
  reproducibility_hash: string;
}

export async function getOptimizationResearchHealth(): Promise<OptimizationResearchHealth> {
  const { data } = await api.get<OptimizationResearchHealth>("/optimization/research/health");
  return data;
}

export async function runOptimizationResearchComprehensive(
  req: ComprehensiveOptimizationRunRequest
): Promise<OptimizationResearchReport> {
  const { data } = await api.post<OptimizationResearchReport>("/optimization/research/run", req);
  return data;
}

export async function runOptimizationScalingStudy(
  req: ScalingStudyRequest
): Promise<ScalingStudyResponse> {
  const { data } = await api.post<ScalingStudyResponse>("/optimization/research/scaling", req);
  return data;
}

export async function runQAOADepthStudy(
  req: QAOADepthStudyRequest
): Promise<QAOADepthStudyResponse> {
  const { data } = await api.post<QAOADepthStudyResponse>("/optimization/research/qaoa-depth", req);
  return data;
}

export async function runShotAnalysisStudy(
  req: ShotAnalysisRequest
): Promise<ShotAnalysisResponse> {
  const { data } = await api.post<ShotAnalysisResponse>("/optimization/research/shot-analysis", req);
  return data;
}

export async function runPenaltyAnalysisStudy(
  req: PenaltyAnalysisRequest
): Promise<PenaltyAnalysisResponse> {
  const { data } = await api.post<PenaltyAnalysisResponse>("/optimization/research/penalty-analysis", req);
  return data;
}

export async function runSolverComparisonStudy(
  req: SolverComparisonRequest
): Promise<SolverComparisonResponse> {
  const { data } = await api.post<SolverComparisonResponse>("/optimization/research/solver-comparison", req);
  return data;
}

export async function runSolutionDistributionStudy(
  req: SolutionDistributionRequest
): Promise<SolutionDistributionResponse> {
  const { data } = await api.post<SolutionDistributionResponse>("/optimization/research/solution-distribution", req);
  return data;
}

export async function runOptimizationNoiseStudy(
  req: OptimizationNoiseRequest
): Promise<OptimizationNoiseResponse> {
  const { data } = await api.post<OptimizationNoiseResponse>("/optimization/research/noise-analysis", req);
  return data;
}

export async function runOptimizationResourceProfiling(
  req: OptimizationResourceRequest
): Promise<OptimizationResourceResponse> {
  const { data } = await api.post<OptimizationResourceResponse>("/optimization/research/resource-analysis", req);
  return data;
}

export async function fetchOptimizationExperiments(
  limit: number = 50
): Promise<OptimizationExperimentSummary[]> {
  const { data } = await api.get<OptimizationExperimentSummary[]>(`/optimization/research/experiments?limit=${limit}`);
  return data;
}

export async function fetchOptimizationExperimentDetail(
  experimentId: string
): Promise<Record<string, any>> {
  const { data } = await api.get<Record<string, any>>(`/optimization/research/experiments/${experimentId}`);
  return data;
}

export async function fetchOptimizationReport(
  reportId: string
): Promise<OptimizationResearchReport> {
  const { data } = await api.get<OptimizationResearchReport>(`/optimization/research/reports/${reportId}`);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 05.8 — UNIFIED REAL ESTATE & INFRASTRUCTURE INTELLIGENCE CONTRACTS
// ═══════════════════════════════════════════════════════════════════════════════

export interface IntelligenceHealthResponse {
  status: string;
  version: string;
  connected_subsystems: string[];
  qml_models_registered: string[];
  optimization_solvers_available: string[];
  supported_scenario_templates: string[];
  disclaimer: string;
}

export interface NormalizedParcelData {
  parcel_id: string;
  name: string;
  latitude: number;
  longitude: number;
  utm_easting: number;
  utm_northing: number;
  area_acres: number;
  price_crore: number;
  price_per_acre_crore: number;
  zone_type: string;
  data_completeness_pct: number;
  source_tier: string;
  is_synthetic_fixture: boolean;
  raw_metadata: Record<string, any>;
}

export interface FeatureMetadataItem {
  name: string;
  value: number | null;
  unit: string;
  is_available: boolean;
  source_tier: string;
  description: string;
}

export interface ParcelFeatureVector {
  parcel_id: string;
  features: FeatureMetadataItem[];
  numerical_vector: number[];
  data_completeness_pct: number;
  provenance_hash: string;
}

export interface SuitabilityFactorScore {
  factor_name: string;
  weight: number;
  distance_km: number | null;
  score_0_to_100: number;
  is_available: boolean;
  source_tier: string;
}

export interface SuitabilityEvaluationResponse {
  parcel_id: string;
  composite_suitability_score: number;
  grade: string;
  factors: SuitabilityFactorScore[];
  environmental_penalty_applied: number;
  defence_restriction_penalty_applied: number;
  data_completeness_pct: number;
  confidence_score: number;
  scientific_summary: string;
}

export interface RiskFactorItem {
  dimension: string;
  risk_score_0_to_100: number;
  weight: number;
  severity: string;
  details: string;
  mitigation_recommendation: string;
}

export interface RiskEvaluationResponse {
  parcel_id: string;
  composite_risk_score: number;
  overall_risk_level: string;
  dimensions: RiskFactorItem[];
  flood_hazard_detected: boolean;
  hill_slope_hazard_detected: boolean;
  defence_buffer_violation: boolean;
  regulatory_friction_index: number;
  scientific_summary: string;
}

export interface FinancialScenarioRecord {
  scenario_name: string;
  acquisition_cost_cr: number;
  construction_cost_cr: number;
  total_project_cost_cr: number;
  projected_revenue_cr: number;
  estimated_net_profit_cr: number;
  roi_pct: number;
  break_even_years: number;
  is_viable: boolean;
  assumptions_summary: string;
}

export interface FinancialScenarioResponse {
  parcel_id: string;
  scenarios: FinancialScenarioRecord[];
  baseline_roi_pct: number;
  sensitivity_analysis: {
    parameter_variations: Record<string, Record<string, number>>;
    downside_stress_test_roi_pct: number;
    upside_stress_test_roi_pct: number;
    base_case_roi_pct: number;
  };
  disclaimer: string;
}

export interface ScenarioComparisonRequest {
  parcel_ids: string[];
  scenarios?: string[];
  budget_cr?: number;
}

export interface ScenarioComparisonResponse {
  comparison_table: Array<{
    parcel_id: string;
    name: string;
    area_acres: number;
    cost_cr: number;
    suitability_score: number;
    suitability_grade: string;
    risk_score: number;
    risk_level: string;
    conservative_roi_pct: number;
    balanced_roi_pct: number;
    aggressive_roi_pct: number;
    break_even_years: number;
    is_viable: boolean;
  }>;
  pareto_efficient_parcels: string[];
  tradeoff_summary: string;
}

export interface QMLPredictionResult {
  model_type: string;
  task: string;
  predicted_class: number;
  predicted_label: string;
  prediction_probability: number;
  classical_baseline_prediction: string;
  classical_baseline_probability: number;
  model_agreement: boolean;
  model_version: string;
  simulation_backend: string;
  uncertainty_limitation: string;
}

export interface PortfolioCandidateItem {
  id: string;
  name: string;
  cost_cr: number;
  area_acres?: number;
  expected_roi_pct: number;
  risk_score: number;
  suitability_score: number;
  micro_market: string;
  latitude: number;
  longitude: number;
}

export interface PortfolioOptimizationRequest {
  candidate_parcels?: PortfolioCandidateItem[];
  candidate_parcel_ids?: string[];
  budget_cr?: number;
  run_qaoa?: boolean;
  qaoa_depth?: number;
  shots?: number;
  seed?: number;
}

export interface SolverSolutionDetail {
  solver_name: string;
  is_quantum: boolean;
  selected_parcel_ids: string[];
  selected_parcel_names: string[];
  total_spent_cr: number;
  budget_cr: number;
  is_feasible: boolean;
  budget_violation_cr: number;
  unpenalized_roi_objective: number;
  raw_qubo_energy: number;
  optimality_gap: number;
  approximation_ratio: number;
  solve_time_ms: number;
  solution_bitstring: string;
  hardware_disclaimer: string;
}

export interface PortfolioOptimizationResponse {
  execution_id: string;
  problem_type: string;
  budget_cr: number;
  candidate_count: number;
  classical_optimal: SolverSolutionDetail;
  qaoa_solution: SolverSolutionDetail | null;
  comparative_summary: string;
  solver_concurrence: boolean;
}

export interface ParcelEvaluationRequest {
  parcel_id?: string;
  custom_parcel?: Record<string, any>;
  budget_cr?: number;
  target_fsi?: number;
  run_qml?: boolean;
  qml_model?: string;
}

export interface DecisionExplanationFactor {
  factor: string;
  impact: "POSITIVE" | "NEGATIVE" | "NEUTRAL";
  weight_importance: "CRITICAL" | "HIGH" | "MODERATE";
  measured_evidence: string;
}

export interface DecisionReportResponse {
  report_id: string;
  execution_id: string;
  timestamp: string;
  parcel_id: string;
  parcel_name: string;
  location_coordinates: { latitude: number; longitude: number };
  recommendation: "STRONG_ACQUISITION" | "QUALIFIED_ACQUISITION" | "FURTHER_DUE_DILIGENCE" | "DEFER_REJECT";
  recommendation_rationale: string;
  suitability: SuitabilityEvaluationResponse;
  risk: RiskEvaluationResponse;
  financial: FinancialScenarioResponse;
  qml_assessment: QMLPredictionResult | null;
  decision_drivers: DecisionExplanationFactor[];
  missing_data_warnings: string[];
  human_review_required: boolean;
  human_review_checklist: string[];
  reproducibility_hash: string;
  disclaimer: string;
}

export interface ExecutionTraceRecord {
  execution_id: string;
  timestamp: number;
  created_at_iso: string;
  task_type: string;
  target_ids: string[];
  status: "SUCCESS" | "FAILED" | "WARNING";
  duration_ms: number;
  summary: string;
  errors: string[];
  reproducibility_hash: string;
}

// ── Intelligence API Client Methods ──────────────────────────────────────────

export async function fetchIntelligenceHealth(): Promise<IntelligenceHealthResponse> {
  const { data } = await api.get<IntelligenceHealthResponse>("/intelligence/health");
  return data;
}

export async function evaluateParcelIntelligence(
  req: ParcelEvaluationRequest
): Promise<DecisionReportResponse> {
  const { data } = await api.post<DecisionReportResponse>("/intelligence/evaluate-parcel", req);
  return data;
}

export async function evaluateBatchIntelligence(
  parcelIds: string[],
  budgetCr: number = 40.0,
  runQml: boolean = true
): Promise<DecisionReportResponse[]> {
  const { data } = await api.post<DecisionReportResponse[]>("/intelligence/evaluate-batch", {
    parcel_ids: parcelIds,
    budget_cr: budgetCr,
    run_qml: runQml,
  });
  return data;
}

export async function evaluateParcelSuitability(
  parcel: Record<string, any>
): Promise<SuitabilityEvaluationResponse> {
  const { data } = await api.post<SuitabilityEvaluationResponse>("/intelligence/suitability", parcel);
  return data;
}

export async function evaluateParcelRisk(
  parcel: Record<string, any>
): Promise<RiskEvaluationResponse> {
  const { data } = await api.post<RiskEvaluationResponse>("/intelligence/risk", parcel);
  return data;
}

export async function evaluateFinancialScenarios(
  parcel: Record<string, any>,
  budgetCr: number = 40.0
): Promise<FinancialScenarioResponse> {
  const { data } = await api.post<FinancialScenarioResponse>(
    `/intelligence/financial-scenario?budget_cr=${budgetCr}`,
    parcel
  );
  return data;
}

export async function compareScenarios(
  req: ScenarioComparisonRequest
): Promise<ScenarioComparisonResponse> {
  const { data } = await api.post<ScenarioComparisonResponse>("/intelligence/scenario/compare", req);
  return data;
}

export async function fetchPortfolioCandidates(): Promise<PortfolioCandidateItem[]> {
  const { data } = await api.post<PortfolioCandidateItem[]>("/intelligence/portfolio/prepare");
  return data;
}

export async function solvePortfolioClassical(
  req: PortfolioOptimizationRequest
): Promise<PortfolioOptimizationResponse> {
  const { data } = await api.post<PortfolioOptimizationResponse>("/intelligence/portfolio/solve-classical", req);
  return data;
}

export async function solvePortfolioQAOA(
  req: PortfolioOptimizationRequest
): Promise<PortfolioOptimizationResponse> {
  const { data } = await api.post<PortfolioOptimizationResponse>("/intelligence/portfolio/solve-qaoa", req);
  return data;
}

export async function comparePortfolioSolvers(
  req: PortfolioOptimizationRequest
): Promise<Record<string, any>> {
  const { data } = await api.post<Record<string, any>>("/intelligence/portfolio/compare", req);
  return data;
}

export async function fetchExecutionTrace(executionId: string): Promise<ExecutionTraceRecord> {
  const { data } = await api.get<ExecutionTraceRecord>(`/intelligence/executions/${executionId}`);
  return data;
}

export async function fetchDecisionReport(reportId: string): Promise<DecisionReportResponse> {
  const { data } = await api.get<DecisionReportResponse>(`/intelligence/reports/${reportId}`);
  return data;
}

export async function fetchDecisionReportMarkdown(reportId: string): Promise<{ report_id: string; markdown: string }> {
  const { data } = await api.get<{ report_id: string; markdown: string }>(`/intelligence/reports/${reportId}/markdown`);
  return data;
}

export async function fetchParcelProvenance(parcelId: string): Promise<Record<string, any>> {
  const { data } = await api.get<Record<string, any>>(`/intelligence/provenance/${parcelId}`);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 05.9: REAL-WORLD DATA ACQUISITION, ENRICHMENT & PERSISTENCE APIS
// ═══════════════════════════════════════════════════════════════════════════════

export type GeospatialDataCategory =
  | "ADMINISTRATIVE"
  | "TRANSPORTATION"
  | "ENVIRONMENTAL"
  | "ECONOMIC_INDUSTRIAL"
  | "BUILDINGS_LAND"
  | "UTILITIES"
  | "SYNTHETIC_BENCHMARK";

export interface DataSourceRecord {
  source_id: string;
  publisher: string;
  dataset_title: string;
  official_source_url: string;
  data_category: GeospatialDataCategory;
  coverage_area: string;
  geometry_type: string;
  native_crs: string;
  license: string;
  usage_restrictions?: string;
  provenance_tier: VerificationStatus;
  is_automated_download_permitted: boolean;
  rate_limit_per_minute: number;
  last_checked?: string;
}

export interface DatasetQualityBreakdown {
  completeness: number;
  geometry_validity: number;
  attribute_validity: number;
  source_reliability: number;
  temporal_freshness: number;
  geographic_coverage: number;
  duplicate_penalty: number;
}

export interface DatasetQualityReport {
  dataset_id: string;
  evaluated_at: string;
  total_features_evaluated: number;
  valid_features_count: number;
  invalid_features_count: number;
  duplicate_features_count: number;
  scores: DatasetQualityBreakdown;
  composite_dqi_score: number;
  rating_label: string;
  issues_detected: string[];
  formula_explanation: string;
}

export interface GeospatialDatasetRecord {
  dataset_id: string;
  source_id: string;
  name: string;
  description?: string;
  data_category: GeospatialDataCategory;
  geometry_type: string;
  crs: string;
  provenance_tier: VerificationStatus;
  current_version: string;
  feature_count: number;
  bounding_box?: {
    min_lat: number;
    max_lat: number;
    min_lng: number;
    max_lng: number;
  };
  status: "PENDING" | "DOWNLOADING" | "VALIDATING" | "PUBLISHED" | "FAILED" | "ARCHIVED";
  is_published: boolean;
  dqi_score?: number;
  last_updated: string;
  attribution_text: string;
  license: string;
}

export interface DatasetVersionItem {
  version_id: string;
  dataset_id: string;
  version_number: string;
  feature_count: number;
  file_format: string;
  file_size_bytes: number;
  sha256_checksum: string;
  created_at: string;
  change_summary: string;
}

export interface DataCoverageSummary {
  total_datasets: number;
  total_features: number;
  category_counts: Record<string, number>;
  provenance_counts: Record<string, number>;
  pmrda_envelope_coverage_pct: number;
  last_database_update: string;
}

export interface FeatureProvenanceDetail {
  feature_id: string;
  feature_name?: string;
  feature_type?: string;
  provenance_tier: VerificationStatus;
  dataset: {
    dataset_id: string;
    dataset_name: string;
    publisher: string;
    license: string;
    dqi_score?: number;
  };
  attribute_provenance: Record<string, {
    attribute_name: string;
    value: any;
    source_dataset_id: string;
    acquisition_date: string;
    measurement_unit?: string;
    calculation_method?: string;
    is_modeled: boolean;
    confidence_score: number;
    notes?: string;
  }>;
  coordinates?: any;
  bounding_box?: Record<string, number>;
  is_topologically_valid: boolean;
}

export async function fetchDataEngineHealth(): Promise<Record<string, any>> {
  const { data } = await api.get<Record<string, any>>("/data/health");
  return data;
}

export async function fetchDataCoverage(): Promise<DataCoverageSummary> {
  const { data } = await api.get<DataCoverageSummary>("/data/coverage");
  return data;
}

export async function fetchDataSources(query?: string, category?: string): Promise<DataSourceRecord[]> {
  const { data } = await api.get<DataSourceRecord[]>("/data/sources", {
    params: { q: query, category },
  });
  return data;
}

export async function registerDataSource(source: Partial<DataSourceRecord>): Promise<DataSourceRecord> {
  const { data } = await api.post<DataSourceRecord>("/data/sources", source);
  return data;
}

export async function fetchGeospatialDatasets(
  category?: string,
  publishedOnly: boolean = false
): Promise<GeospatialDatasetRecord[]> {
  const { data } = await api.get<GeospatialDatasetRecord[]>("/data/datasets", {
    params: { category, published_only: publishedOnly },
  });
  return data;
}

export async function fetchDatasetDetails(datasetId: string): Promise<GeospatialDatasetRecord> {
  const { data } = await api.get<GeospatialDatasetRecord>(`/data/datasets/${datasetId}`);
  return data;
}

export async function fetchDatasetFeaturesGeoJSON(
  datasetId: string,
  limit: number = 2000
): Promise<any> {
  const { data } = await api.get<any>(`/data/datasets/${datasetId}/features`, {
    params: { limit, as_geojson: true },
  });
  return data;
}

export async function fetchDatasetQuality(datasetId: string): Promise<DatasetQualityReport> {
  const { data } = await api.get<DatasetQualityReport>(`/data/datasets/${datasetId}/quality`);
  return data;
}

export async function fetchDatasetVersions(datasetId: string): Promise<DatasetVersionItem[]> {
  const { data } = await api.get<DatasetVersionItem[]>(`/data/datasets/${datasetId}/versions`);
  return data;
}

export async function uploadDatasetFile(formData: FormData): Promise<GeospatialDatasetRecord> {
  const { data } = await api.post<GeospatialDatasetRecord>("/data/datasets/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function importDatasetFromUrl(payload: {
  url: string;
  dataset_name: string;
  source_id: string;
  data_category: GeospatialDataCategory;
  provenance_tier?: VerificationStatus;
  auto_publish?: boolean;
  description?: string;
}): Promise<GeospatialDatasetRecord> {
  const { data } = await api.post<GeospatialDatasetRecord>("/data/datasets/import", payload);
  return data;
}

export async function fetchFeatureProvenanceDetail(featureId: string): Promise<FeatureProvenanceDetail> {
  const { data } = await api.get<FeatureProvenanceDetail>(`/data/features/${encodeURIComponent(featureId)}/provenance`);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 06 — ADVANCED INFRASTRUCTURE INTELLIGENCE CLIENT & CONTRACTS
// ═══════════════════════════════════════════════════════════════════════════════

export type InfrastructureCategory =
  | "TRANSPORTATION"
  | "INDUSTRIAL_LOGISTICS"
  | "UTILITIES"
  | "ENVIRONMENTAL"
  | "CIVIC";

export type CapacityStatus =
  | "VERIFIED_CAPACITY"
  | "PROXIMITY_ONLY"
  | "ESTIMATED"
  | "UNVERIFIED"
  | "UNAVAILABLE";

export type DevelopmentUseCase =
  | "RESIDENTIAL"
  | "COMMERCIAL"
  | "INDUSTRIAL"
  | "WAREHOUSING_LOGISTICS"
  | "IT_PARK"
  | "DATA_CENTER"
  | "MIXED_USE"
  | "INFRASTRUCTURE_FACILITY";

export type SuitabilityTier =
  | "HIGHLY_SUITABLE"
  | "SUITABLE"
  | "CONDITIONALLY_SUITABLE"
  | "UNSUITABLE";

export interface InfrastructureAssetRecord {
  asset_id: string;
  name: string;
  category: InfrastructureCategory;
  asset_type: string;
  lat: number;
  lng: number;
  jurisdiction: string;
  operating_characteristics: Record<string, any>;
  capacity_status: CapacityStatus;
  capacity_details?: Record<string, any> | null;
  provenance_tier: VerificationStatus;
  source_id: string;
  attribution: string;
  geometry_geojson?: Record<string, any> | null;
}

export interface RoadConnectivityAnalysis {
  nearest_highway_name: string;
  nearest_highway_distance_km: number;
  nearest_expressway_name: string;
  nearest_expressway_distance_km: number;
  nearest_metro_station_name: string;
  nearest_metro_distance_km: number;
  nearest_railway_station_name: string;
  nearest_railway_distance_km: number;
  nearest_airport_name: string;
  nearest_airport_distance_km: number;
  road_density_km_per_sqkm: number;
  circuity_factor: number;
  network_distance_km: number;
  straight_line_distance_km: number;
  estimated_transit_time_free_min: number;
  estimated_transit_time_peak_min: number;
  alternative_routes_count: number;
  connectivity_gaps: string[];
}

export interface IndustrialLogisticsAnalysis {
  industrial_accessibility_score: number;
  logistics_connectivity_score: number;
  nearest_midc_estate_name: string;
  nearest_midc_distance_km: number;
  nearest_it_park_name: string;
  nearest_it_park_distance_km: number;
  nearest_freight_terminal_name: string;
  nearest_freight_terminal_distance_km: number;
  nearby_industrial_clusters: Array<Record<string, any>>;
  transport_dependency_note: string;
  potential_bottlenecks: string[];
  warehouse_suitability_score: number;
  manufacturing_suitability_score: number;
  data_center_suitability_score: number;
}

export interface UtilitiesProximityAnalysis {
  nearest_substation_name: string;
  nearest_substation_distance_m: number;
  nearest_substation_voltage: string;
  nearest_water_treatment_name: string;
  nearest_water_treatment_distance_m: number;
  nearest_sewage_treatment_name: string;
  nearest_sewage_treatment_distance_m: number;
  nearest_waste_facility_name: string;
  nearest_waste_facility_distance_m: number;
  capacity_status: CapacityStatus;
  capacity_disclaimer: string;
  utility_accessibility_score: number;
  identified_utility_gaps: string[];
}

export interface EnvironmentalAnalysis {
  nearest_river_name: string;
  nearest_river_distance_m: number;
  in_blue_flood_zone: boolean;
  in_red_flood_zone: boolean;
  flood_hazard_level: string;
  terrain_elevation_m: number;
  terrain_slope_pct: number;
  slope_category: string;
  is_bdp_or_hill_zone: boolean;
  in_forest_reserve_buffer: boolean;
  environmental_constraint_score: number;
  restriction_flags: string[];
  statutory_disclaimer: string;
}

export interface NetworkResilienceAnalysis {
  resilience_score: number;
  redundancy_level: string;
  single_points_of_failure_detected: string[];
  egress_corridors_count: number;
  network_bottleneck_index: number;
  isolated_node_risk: boolean;
}

export interface InfrastructureGapAnalysis {
  observed_gaps: string[];
  data_deficiencies: string[];
  infrastructure_density_percentile: number;
  gap_severity_index: number;
  distinction_note: string;
}

export interface SuitabilityScoreBreakdown {
  development_use_case: DevelopmentUseCase;
  composite_suitability_score: number;
  suitability_tier: SuitabilityTier;
  factor_scores: Record<string, number>;
  positive_drivers: string[];
  negative_drivers: string[];
  missing_data_alarms: string[];
  confidence_score: number;
}

export interface InfrastructureSiteEvaluation {
  evaluation_id: string;
  site_id: string;
  site_name: string;
  lat: number;
  lng: number;
  target_use_case: DevelopmentUseCase;
  transportation: RoadConnectivityAnalysis;
  logistics: IndustrialLogisticsAnalysis;
  utilities: UtilitiesProximityAnalysis;
  environmental: EnvironmentalAnalysis;
  resilience: NetworkResilienceAnalysis;
  gaps: InfrastructureGapAnalysis;
  suitability: SuitabilityScoreBreakdown;
  provenance_hash: string;
  evaluated_at: string;
}

export interface SiteEvaluationRequest {
  site_id?: string;
  site_name?: string;
  lat: number;
  lng: number;
  target_use_case?: DevelopmentUseCase;
  custom_weights?: Record<string, number>;
}

export interface SiteComparisonRequest {
  sites: SiteEvaluationRequest[];
  target_use_case?: DevelopmentUseCase;
}

export interface SiteComparisonResponse {
  comparison_id: string;
  target_use_case: DevelopmentUseCase;
  evaluated_sites: InfrastructureSiteEvaluation[];
  ranking: Array<Record<string, any>>;
  pareto_frontier_sites: string[];
  trade_off_analysis: string;
}

export interface FacilityLocationOptimizationRequest {
  problem_name?: string;
  candidate_site_ids?: string[];
  custom_candidate_sites?: Array<Record<string, any>>;
  num_facilities_to_open?: number;
  redundancy_penalty_radius_km?: number;
  use_quantum_qaoa?: boolean;
  qaoa_reps?: number;
  qaoa_shots?: number;
}

export interface FacilityLocationOptimizationResponse {
  optimization_id: string;
  problem_name: string;
  num_facilities_to_open: number;
  candidate_sites_count: number;
  demand_points_count: number;
  classical_solution: Record<string, any>;
  qaoa_solution?: Record<string, any> | null;
  solution_agreement_pct?: number | null;
  selected_facility_locations: Array<Record<string, any>>;
  total_demand_weighted_distance_km: number;
  total_setup_cost_crore: number;
  execution_duration_sec: number;
  scientific_narrative: string;
  provenance_hash: string;
}

export interface InfrastructureReportRequest {
  evaluation_id?: string;
  site_evaluation?: InfrastructureSiteEvaluation;
  include_methodology?: boolean;
  include_due_diligence_checklist?: boolean;
}

export interface InfrastructureReportResponse {
  report_id: string;
  evaluation_id: string;
  site_name: string;
  markdown_content: string;
  executive_summary: string;
  integrity_hash: string;
  generated_at: string;
}

export interface InfrastructureHealthResponse {
  status: string;
  version: string;
  registered_assets_count: number;
  graph_nodes_count: number;
  graph_edges_count: number;
  spatial_index_status: string;
  database_status: string;
  supported_use_cases: string[];
}

export async function fetchInfrastructureHealth(): Promise<InfrastructureHealthResponse> {
  const { data } = await api.get<InfrastructureHealthResponse>("/infrastructure/health");
  return data;
}

export async function fetchInfrastructureAssets(
  category?: InfrastructureCategory,
  asset_type?: string
): Promise<InfrastructureAssetRecord[]> {
  const { data } = await api.get<InfrastructureAssetRecord[]>("/infrastructure/assets", {
    params: { category, asset_type },
  });
  return data;
}

export async function fetchInfrastructureAssetById(assetId: string): Promise<InfrastructureAssetRecord> {
  const { data } = await api.get<InfrastructureAssetRecord>(`/infrastructure/assets/${encodeURIComponent(assetId)}`);
  return data;
}

export async function evaluateInfrastructureSite(
  request: SiteEvaluationRequest
): Promise<InfrastructureSiteEvaluation> {
  const { data } = await api.post<InfrastructureSiteEvaluation>("/infrastructure/analyze/site", request);
  return data;
}

export async function analyzeAccessibilityProfile(lat: number, lng: number): Promise<Record<string, any>> {
  const { data } = await api.post<Record<string, any>>("/infrastructure/analyze/accessibility", { lat, lng });
  return data;
}

export async function analyzeTransportation(lat: number, lng: number): Promise<RoadConnectivityAnalysis> {
  const { data } = await api.post<RoadConnectivityAnalysis>("/infrastructure/analyze/transport", { lat, lng });
  return data;
}

export async function analyzeLogistics(lat: number, lng: number): Promise<IndustrialLogisticsAnalysis> {
  const { data } = await api.post<IndustrialLogisticsAnalysis>("/infrastructure/analyze/logistics", { lat, lng });
  return data;
}

export async function analyzeUtilities(lat: number, lng: number): Promise<UtilitiesProximityAnalysis> {
  const { data } = await api.post<UtilitiesProximityAnalysis>("/infrastructure/analyze/utilities", { lat, lng });
  return data;
}

export async function analyzeEnvironment(lat: number, lng: number): Promise<EnvironmentalAnalysis> {
  const { data } = await api.post<EnvironmentalAnalysis>("/infrastructure/analyze/environment", { lat, lng });
  return data;
}

export async function analyzeNetworkRoute(
  origin: string,
  destination: string,
  weightKey: string = "time_peak_min"
): Promise<Record<string, any>> {
  const { data } = await api.post<Record<string, any>>("/infrastructure/analyze/network", {
    origin_node: origin,
    destination_node: destination,
    weight_key: weightKey,
  });
  return data;
}

export async function analyzeResilience(lat: number, lng: number): Promise<NetworkResilienceAnalysis> {
  const { data } = await api.post<NetworkResilienceAnalysis>("/infrastructure/analyze/resilience", { lat, lng });
  return data;
}

export async function compareInfrastructureSites(
  request: SiteComparisonRequest
): Promise<SiteComparisonResponse> {
  const { data } = await api.post<SiteComparisonResponse>("/infrastructure/compare/sites", request);
  return data;
}

export async function optimizeFacilityLocation(
  request: FacilityLocationOptimizationRequest
): Promise<FacilityLocationOptimizationResponse> {
  const { data } = await api.post<FacilityLocationOptimizationResponse>(
    "/infrastructure/optimize/facility-location",
    request
  );
  return data;
}

export async function fetchInfrastructureExecutionTrace(
  executionId: string
): Promise<InfrastructureSiteEvaluation> {
  const { data } = await api.get<InfrastructureSiteEvaluation>(
    `/infrastructure/executions/${encodeURIComponent(executionId)}`
  );
  return data;
}

export async function generateInfrastructureReport(
  request: InfrastructureReportRequest
): Promise<InfrastructureReportResponse> {
  const { data } = await api.post<InfrastructureReportResponse>("/infrastructure/report/generate", request);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════
// PHASE 07.3 — DEVELOPMENT SCENARIO & 3D MASSING TYPES & CLIENT
// ═══════════════════════════════════════════════════════════════════════

export type BuildingTypology =
  | "RESIDENTIAL_AFFORDABLE"
  | "RESIDENTIAL_STANDARD"
  | "RESIDENTIAL_PREMIUM"
  | "COMMERCIAL_OFFICE"
  | "RETAIL_COMMERCIAL"
  | "INDUSTRIAL_MANUFACTURING"
  | "WAREHOUSE_LOGISTICS"
  | "MIXED_USE_INTEGRATED"
  | "INSTITUTIONAL";

export type MassingBlockType =
  | "PODIUM"
  | "TOWER"
  | "RESIDENTIAL_BLOCK"
  | "OFFICE_BLOCK"
  | "RETAIL_BASE"
  | "LOGISTICS_BAY"
  | "MANUFACTURING_SHED"
  | "AMENITY_CLUBHOUSE"
  | "PARKING_STRUCTURE";

export type ScenarioValidationStatus =
  | "WITHIN_VERIFIED_LIMITS"
  | "WITHIN_INDICATIVE_LIMITS"
  | "EXCEEDS_DEVELOPMENT_CAPACITY"
  | "CONSTRAINT_VIOLATION"
  | "REQUIRES_REGULATORY_REVIEW"
  | "BLOCKED";

export interface TypologyParameters {
  typology: BuildingTypology;
  typology_label: string;
  description: string;
  floor_to_floor_height_m: number;
  typical_floor_plate_min_sqm: number;
  typical_floor_plate_max_sqm: number;
  core_circulation_pct: number;
  efficiency_ratio: number;
  parking_norm_ecs_per_100sqm: number;
  parking_norm_description: string;
  max_typical_floors: number;
  target_coverage_pct: number;
  structural_system: string;
  mep_complexity: string;
  indicative_cost_per_sqft: number;
  construction_speed_months_base: number;
  color_hex: string;
  statutory_standard: string;
  provenance_tag: string;
  is_user_configurable: boolean;
}

export interface BuildingBlockMassing {
  block_id: string;
  block_name: string;
  block_type: MassingBlockType;
  floor_count: number;
  floor_to_floor_height_m: number;
  total_height_m: number;
  base_elevation_m: number;
  footprint_sqm: number;
  footprint_sqft: number;
  gross_floor_area_sqm: number;
  gross_floor_area_sqft: number;
  efficiency_pct: number;
  net_usable_area_sqm: number;
  polygon_coordinates_wgs84: number[][];
  color_hex: string;
  orientation_deg: number;
  notes?: string;
}

export interface DevelopmentScenario {
  scenario_id: string;
  parcel_id: string;
  parent_scenario_id?: string | null;
  version: number;
  scenario_name: string;
  typology: BuildingTypology;
  description: string;
  blocks: BuildingBlockMassing[];
  gross_plot_area_sqm: number;
  net_plot_area_sqm: number;
  total_bua_sqm: number;
  total_bua_sqft: number;
  achieved_fsi: number;
  total_footprint_sqm: number;
  ground_coverage_pct: number;
  open_space_sqm: number;
  open_space_pct: number;
  mandatory_rg_provided_sqm: number;
  parking_bays_required: number;
  parking_bays_provided: number;
  estimated_cost_crore: number;
  estimated_duration_months: number;
  validation_status: ScenarioValidationStatus;
  validation_messages: string[];
  is_statutory_compliant: boolean;
  permissible_fsi?: number;
  statutory_max_bua_sqm?: number;
  statutory_max_bua_sqft?: number;
  fsi_headroom?: number;
  fsi_headroom_sqft?: number;
  fsi_consumption_efficiency_pct?: number;
  statutory_comparison_rationale?: string;
  created_at: string;
  updated_at: string;
  created_by: string;
}

export interface ScenarioMassingGeoJSONResponse {
  scenario_id: string;
  parcel_id: string;
  feature_collection: {
    type: "FeatureCollection";
    features: Array<{
      type: "Feature";
      id: string;
      geometry: {
        type: "Polygon";
        coordinates: number[][][];
      };
      properties: Record<string, any>;
    }>;
  };
  setback_boundary_geojson?: {
    type: "Feature";
    geometry: {
      type: "Polygon";
      coordinates: number[][][];
    };
    properties: Record<string, any>;
  };
  open_space_geojson?: {
    type: "Feature";
    geometry: {
      type: "Polygon";
      coordinates: number[][][];
    };
    properties: Record<string, any>;
  };
  metadata: Record<string, any>;
}

export interface ScenarioValidationResult {
  scenario_id: string;
  status: ScenarioValidationStatus;
  is_compliant: boolean;
  fsi_compliance: Record<string, any>;
  coverage_compliance: Record<string, any>;
  setback_compliance: Record<string, any>;
  height_compliance: Record<string, any>;
  open_space_compliance: Record<string, any>;
  environmental_compliance: Record<string, any>;
  violations: string[];
  warnings: string[];
  recommendations: string[];
  confidence_state: string;
  provenance_hash: string;
}

export interface ScenarioComparisonReport {
  parcel_id: string;
  scenarios: DevelopmentScenario[];
  comparison_metrics: Array<{
    metric_key: string;
    label: string;
    unit: string;
    values: Record<string, any>;
  }>;
  ranked_scenarios: Array<{
    scenario_id: string;
    scenario_name: string;
    typology: string;
    composite_score: number;
    total_bua_sqft: number;
    achieved_fsi: number;
    estimated_cost_crore: number;
    estimated_duration_months: number;
    validation_status: string;
    score_breakdown: Record<string, number>;
  }>;
  trade_off_analysis: string;
  recommended_scenario_id?: string | null;
  evaluated_at: string;
}

export interface RegulatoryProfileResponse {
  parcel_id: string;
  parcel_name: string;
  planning_authority: string;
  identified_zone: string;
  fsi_entitlements: {
    base_fsi: number;
    premium_fsi_max: number;
    tdr_max: number;
    ancillary_fsi_ratio: number;
    total_maximum_potential_fsi: number;
    governing_road_width_m: number;
    applicable_regulation: string;
    disclaimer: string;
  };
  setbacks: {
    front_setback_m: number;
    rear_setback_m: number;
    side_setback_1_m: number;
    side_setback_2_m: number;
    governing_height_m: number;
  };
  coverage_norms: {
    max_permissible_coverage_pct: number;
    min_open_space_pct: number;
    mandatory_rg_pct: number;
  };
  height_restrictions: {
    max_permissible_height_m: number;
    governing_reason: string;
    road_width_governed_limit_m: number;
    airport_funnel_noc_required: boolean;
    defence_clearance_required: boolean;
  };
  special_overlays: string[];
  statutory_disclaimers: string[];
  confidence_state: string;
  evaluated_at: string;
  provenance_hash: string;
}

export interface ScenarioGenerateRequest {
  parcel_id: string;
  typologies?: BuildingTypology[];
  target_road_width_m?: number;
  fsi_override?: number;
  custom_name?: string;
}

export interface ScenarioUpdateRequest {
  scenario_id: string;
  scenario_name?: string;
  block_updates?: Array<{
    block_id: string;
    floor_count?: number;
    footprint_sqm?: number;
    floor_to_floor_height_m?: number;
  }>;
  typology?: BuildingTypology;
  parking_bays_provided?: number;
}

export interface ScenarioCompareRequest {
  parcel_id: string;
  scenario_ids: string[];
  optimization_objective?: "BALANCED" | "MAX_YIELD" | "LOW_RISK" | "FASTEST";
}

// ── Development Scenario API Client Functions ─────────────────────────

export async function fetchTypologies(): Promise<TypologyParameters[]> {
  const { data } = await api.get<TypologyParameters[]>("/development/typologies");
  return data;
}

export async function fetchTypologyById(typology: BuildingTypology): Promise<TypologyParameters> {
  const { data } = await api.get<TypologyParameters>(`/development/typologies/${typology}`);
  return data;
}

export async function fetchParcelRegulatoryProfile(
  parcelId: string,
  roadWidthM?: number
): Promise<RegulatoryProfileResponse> {
  const params = roadWidthM ? { road_width_m: roadWidthM } : {};
  const { data } = await api.get<RegulatoryProfileResponse>(
    `/development/parcels/${encodeURIComponent(parcelId)}/regulatory-profile`,
    { params }
  );
  return data;
}

export async function generateDevelopmentScenarios(
  request: ScenarioGenerateRequest
): Promise<{
  parcel_id: string;
  parcel_name: string;
  scenarios_count: number;
  results: Array<{
    scenario: DevelopmentScenario;
    massing: ScenarioMassingGeoJSONResponse;
  }>;
}> {
  const { data } = await api.post("/development/scenarios/generate", request);
  return data;
}

export async function fetchDevelopmentScenario(scenarioId: string): Promise<DevelopmentScenario> {
  const { data } = await api.get<DevelopmentScenario>(
    `/development/scenarios/${encodeURIComponent(scenarioId)}`
  );
  return data;
}

export async function fetchParcelScenarios(parcelId: string): Promise<DevelopmentScenario[]> {
  const { data } = await api.get<DevelopmentScenario[]>(
    `/development/parcels/${encodeURIComponent(parcelId)}/scenarios`
  );
  return data;
}

export async function updateDevelopmentScenario(
  scenarioId: string,
  request: ScenarioUpdateRequest
): Promise<DevelopmentScenario> {
  const { data } = await api.post<DevelopmentScenario>(
    `/development/scenarios/${encodeURIComponent(scenarioId)}/update`,
    request
  );
  return data;
}

export async function duplicateDevelopmentScenario(
  scenarioId: string,
  newName?: string
): Promise<DevelopmentScenario> {
  const params = newName ? { name: newName } : {};
  const { data } = await api.post<DevelopmentScenario>(
    `/development/scenarios/${encodeURIComponent(scenarioId)}/duplicate`,
    null,
    { params }
  );
  return data;
}

export async function fetchScenarioMassingGeoJSON(
  scenarioId: string
): Promise<ScenarioMassingGeoJSONResponse> {
  const { data } = await api.post<ScenarioMassingGeoJSONResponse>(
    "/development/massing/generate",
    null,
    { params: { scenario_id: scenarioId } }
  );
  return data;
}

export async function validateDevelopmentScenario(
  scenarioId: string
): Promise<ScenarioValidationResult> {
  const { data } = await api.post<ScenarioValidationResult>(
    "/development/scenarios/validate",
    null,
    { params: { scenario_id: scenarioId } }
  );
  return data;
}

export async function compareDevelopmentScenarios(
  request: ScenarioCompareRequest
): Promise<ScenarioComparisonReport> {
  const { data } = await api.post<ScenarioComparisonReport>(
    "/development/scenarios/compare",
    request
  );
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// PHASE 07.4 — CONSTRUCTION COST & MATERIAL INTELLIGENCE TYPES & CLIENT
// ═══════════════════════════════════════════════════════════════════════════════

export type AreaCalculationBasis =
  | "GROSS_BUILT_UP_AREA"
  | "CHARGEABLE_BUILT_UP_AREA"
  | "PLINTH_AREA"
  | "CARPET_AREA";

export type CostProvenanceTier =
  | "OFFICIAL_PWD_SSR"
  | "CPWD_SCHEDULE"
  | "MARKET_BENCHMARK"
  | "CONTRACTOR_QUOTATION"
  | "USER_OVERRIDE"
  | "SYNTHETIC_DEMO";

export type CostComponentCategory =
  | "SITE_PREPARATION"
  | "EXCAVATION_EARTHWORK"
  | "FOUNDATION_SUBSTRUCTURE"
  | "RCC_SUPERSTRUCTURE"
  | "STRUCTURAL_STEEL_REINFORCEMENT"
  | "MASONRY_BLOCKWORK"
  | "ROOFING_AND_PARAPET"
  | "WATERPROOFING"
  | "DOORS_AND_WINDOWS"
  | "FLOORING_AND_TILING"
  | "PLASTERING_AND_PAINTING"
  | "ELECTRICAL_SYSTEMS"
  | "PLUMBING_AND_SANITARY"
  | "HVAC_SYSTEMS"
  | "FIRE_FIGHTING_SAFETY"
  | "LIFTS_VERTICAL_TRANSPORT"
  | "EXTERNAL_DEVELOPMENT"
  | "LANDSCAPING_HORTICULTURE"
  | "SITE_UTILITIES_INFRA"
  | "CONTINGENCY_ALLOWANCE";

export interface ConstructionRateRecord {
  rate_id: string;
  item_name: string;
  category: CostComponentCategory;
  unit: string;
  rate_value: number;
  currency: string;
  geographic_applicability: string;
  source_organization: string;
  source_document: string;
  effective_date: string;
  expiry_review_date?: string;
  provenance_tier: CostProvenanceTier;
  confidence: number;
  tax_treatment: string;
  notes?: string;
  is_user_editable: boolean;
}

export interface ComponentCostItem {
  component_id: string;
  component_name: string;
  category: CostComponentCategory;
  quantity: number;
  unit: string;
  unit_rate: number;
  estimated_cost_inr: number;
  estimated_cost_crore: number;
  percentage_of_total: number;
  rate_source: string;
  rate_date: string;
  provenance: CostProvenanceTier;
  confidence: number;
  assumptions: string;
}

export interface MaterialQuantityItem {
  material_id: string;
  material_name: string;
  unit: string;
  coefficient: number;
  coefficient_unit: string;
  base_quantity: number;
  wastage_pct: number;
  gross_quantity: number;
  unit_rate_inr: number;
  total_material_cost_crore: number;
  specification_standard: string;
  source_reference: string;
  uncertainty_range_pct: number;
}

export interface MaterialQuantityReport {
  scenario_id: string;
  area_basis: AreaCalculationBasis;
  basis_area_sqft: number;
  basis_area_sqm: number;
  concrete_volume_cum: number;
  reinforcement_steel_mt: number;
  cement_bags: number;
  sand_cum: number;
  aggregate_cum: number;
  masonry_blocks_sqm: number;
  flooring_sqm: number;
  paint_area_sqm: number;
  waterproofing_sqm: number;
  items: MaterialQuantityItem[];
  total_materials_cost_crore: number;
  disclaimer: string;
}

export interface LabourEquipmentItem {
  trade_or_equipment: string;
  category: "LABOUR" | "EQUIPMENT" | "SUPERVISION" | string;
  unit: string;
  quantity: number;
  daily_or_monthly_rate_inr: number;
  total_cost_inr: number;
  total_cost_crore: number;
  productivity_basis: string;
  source: string;
}

export interface LabourEquipmentReport {
  scenario_id: string;
  skilled_labour_mandays: number;
  unskilled_labour_mandays: number;
  supervisory_manmonths: number;
  total_labour_cost_crore: number;
  equipment_cost_crore: number;
  items: LabourEquipmentItem[];
  peak_workers_count: number;
  assumptions: string[];
}

export interface CostScenarioTierItem {
  scenario_tier: "LOW_COST" | "BASE_COST" | "HIGH_COST" | string;
  total_construction_cost_crore: number;
  blended_cost_per_sqft: number;
  blended_cost_per_sqm: number;
  hard_cost_crore: number;
  mep_cost_crore: number;
  finishes_cost_crore: number;
  external_infra_cost_crore: number;
  contingency_crore: number;
  gst_tax_crore: number;
  assumptions: string[];
}

export interface SensitivityVariableImpact {
  variable_name: string;
  base_value: string;
  variation_pct: number;
  resulting_total_cost_crore: number;
  resulting_cost_per_sqft: number;
  cost_delta_crore: number;
}

export interface SensitivityAnalysisReport {
  scenario_id: string;
  baseline_cost_crore: number;
  baseline_cost_per_sqft: number;
  sensitivity_matrix: SensitivityVariableImpact[];
  risk_summary: string;
}

export interface ComprehensiveCostEstimateResponse {
  execution_id: string;
  scenario_id: string;
  parcel_id: string;
  typology: BuildingTypology;
  area_basis: AreaCalculationBasis;
  basis_area_sqft: number;
  basis_area_sqm: number;
  total_cost_crore: number;
  blended_cost_per_sqft: number;
  blended_cost_per_sqm: number;
  components: ComponentCostItem[];
  material_summary: MaterialQuantityReport;
  labour_equipment_summary: LabourEquipmentReport;
  scenarios_range: Record<string, CostScenarioTierItem>;
  sensitivity_analysis: SensitivityAnalysisReport;
  financial_bridge: Record<string, any>;
  provenance_hash: string;
  engine_version: string;
  created_at: string;
}

export interface CostEstimateRequest {
  scenario_id: string;
  area_basis?: AreaCalculationBasis;
  contingency_pct?: number;
  gst_rate_pct?: number;
  custom_rate_overrides?: Record<string, number>;
  quality_tier?: "ECONOMY" | "STANDARD" | "LUXURY";
}

// ── Construction Cost API Client Functions ────────────────────────────

export async function fetchCostEngineHealth(): Promise<{
  status: string;
  engine: string;
  version: string;
  jurisdiction: string;
  registered_rates_count: number;
  supported_typologies_count: number;
  cost_components_count: number;
  storage: string;
}> {
  const { data } = await api.get("/development/cost/health");
  return data;
}

export async function fetchConstructionRates(
  category?: CostComponentCategory,
  provenance?: CostProvenanceTier
): Promise<ConstructionRateRecord[]> {
  const params: Record<string, string> = {};
  if (category) params.category = category;
  if (provenance) params.provenance = provenance;
  const { data } = await api.get<ConstructionRateRecord[]>("/development/cost/rates", { params });
  return data;
}

export async function updateConstructionRate(
  rate: ConstructionRateRecord
): Promise<ConstructionRateRecord> {
  const { data } = await api.post<ConstructionRateRecord>("/development/cost/rates", rate);
  return data;
}

export async function estimateConstructionCost(
  request: CostEstimateRequest
): Promise<ComprehensiveCostEstimateResponse> {
  const { data } = await api.post<ComprehensiveCostEstimateResponse>(
    "/development/cost/estimate",
    request
  );
  return data;
}

export async function estimateMaterialQuantities(request: {
  scenario_id?: string;
  typology: BuildingTypology;
  built_up_area_sqm: number;
  area_basis?: AreaCalculationBasis;
}): Promise<MaterialQuantityReport> {
  const { data } = await api.post<MaterialQuantityReport>(
    "/development/cost/materials",
    request
  );
  return data;
}

export async function estimateLabourAndEquipment(request: {
  scenario_id?: string;
  typology: BuildingTypology;
  built_up_area_sqm: number;
  estimated_duration_months?: number;
  area_basis?: AreaCalculationBasis;
}): Promise<LabourEquipmentReport> {
  const { data } = await api.post<LabourEquipmentReport>(
    "/development/cost/labour",
    request
  );
  return data;
}

export async function compareConstructionCosts(request: {
  scenario_ids: string[];
  quality_tier?: string;
  area_basis?: AreaCalculationBasis;
}): Promise<{
  scenarios_compared: number;
  cheapest_scenario: string;
  most_expensive_scenario: string;
  comparisons: Array<{
    scenario_id: string;
    scenario_name: string;
    typology: string;
    basis_area_sqft: number;
    total_cost_crore: number;
    blended_cost_per_sqft: number;
    hard_cost_crore: number;
    concrete_cum: number;
    steel_mt: number;
    skilled_mandays: number;
    unskilled_mandays: number;
    peak_workers: number;
  }>;
}> {
  const { data } = await api.post("/development/cost/compare", request);
  return data;
}

export async function fetchCostExecution(
  executionId: string
): Promise<ComprehensiveCostEstimateResponse> {
  const { data } = await api.get<ComprehensiveCostEstimateResponse>(
    `/development/cost/executions/${encodeURIComponent(executionId)}`
  );
  return data;
}

export async function fetchLatestCostExecutionForScenario(
  scenarioId: string
): Promise<ComprehensiveCostEstimateResponse> {
  const { data } = await api.get<ComprehensiveCostEstimateResponse>(
    `/development/cost/executions/scenario/${encodeURIComponent(scenarioId)}`
  );
  return data;
}

export async function generateCostReport(request: {
  execution_id?: string;
  scenario_id?: string;
}): Promise<{
  execution_id: string;
  scenario_id: string;
  report_markdown: string;
  created_at: string;
}> {
  const { data } = await api.post("/development/cost/report", request);
  return data;
}

// ============================================================================
// PHASE 07.5 — PROJECT SCHEDULING & ENGINEERING RISK TYPES & APIS
// ============================================================================

export type TaskStatus = "NOT_STARTED" | "IN_PROGRESS" | "COMPLETED" | "BLOCKED" | "DELAYED";

export type ProjectStage =
  | "PRELIMINARY_INVESTIGATION"
  | "SURVEY_SITE_INVESTIGATION"
  | "CONCEPT_DETAILED_DESIGN"
  | "REGULATORY_APPROVALS"
  | "PROCUREMENT_PLANNING"
  | "MOBILIZATION"
  | "SITE_PREPARATION"
  | "EXCAVATION_EARTHWORK"
  | "FOUNDATION_SUBSTRUCTURE"
  | "STRUCTURAL_CONSTRUCTION"
  | "MASONRY_ENVELOPE"
  | "ROOFING_WATERPROOFING"
  | "ELECTRICAL_PLUMBING"
  | "HVAC_FIRE_PROTECTION"
  | "FLOORING_FINISHING"
  | "EXTERNAL_INFRASTRUCTURE"
  | "TESTING_COMMISSIONING"
  | "HANDOVER";

export interface ScheduleTask {
  task_id: string;
  task_name: string;
  description: string;
  stage: ProjectStage;
  work_package: string;
  duration_days: number;
  start_date: string;
  end_date: string;
  dependencies: string[];
  responsible_role: string;
  required_resources?: Record<string, number>;
  cost_allocation_inr: number;
  cost_allocation_crore: number;
  progress_status: TaskStatus;
  assumptions: string;
  provenance: string;
  confidence: number;
  early_start_day: number;
  early_finish_day: number;
  late_start_day: number;
  late_finish_day: number;
  total_float_days: number;
  free_float_days: number;
  is_critical: boolean;
}

export interface ProjectCalendarConfig {
  working_days_per_week: number;
  work_shifts_per_day: number;
  hours_per_shift: number;
  holidays: string[];
  monsoon_months: number[];
  monsoon_productivity_factor: number;
}

export interface MilestoneRecord {
  milestone_id: string;
  name: string;
  target_date: string;
  linked_task_id: string;
  is_critical: boolean;
  status: string;
  description: string;
}

export interface ResourceUtilizationSnapshot {
  period_index: number;
  period_label: string;
  date: string;
  skilled_labour_count: number;
  unskilled_labour_count: number;
  engineers_count: number;
  supervisors_count: number;
  equipment_deployed: Record<string, number>;
  has_resource_conflict: boolean;
  conflict_details?: string | null;
}

export interface MonthlyCashFlowItem {
  month_index: number;
  year_month: string;
  stage_breakdown: Record<string, number>;
  planned_expenditure_crore: number;
  cumulative_expenditure_crore: number;
  budget_utilization_pct: number;
  retention_held_crore: number;
  net_payment_milestone_crore: number;
}

export interface ConstructionCashFlowPlan {
  scenario_id: string;
  total_budget_crore: number;
  monthly_flows: MonthlyCashFlowItem[];
  peak_monthly_funding_crore: number;
  peak_month_index: number;
  retention_total_crore: number;
  assumptions: string[];
}

export interface MonteCarloDelaySimulationResult {
  simulation_runs: number;
  random_seed: number;
  deterministic_duration_days: number;
  deterministic_completion_date: string;
  mean_duration_days: number;
  median_duration_days: number;
  p50_completion_date: string;
  p80_duration_days: number;
  p80_completion_date: string;
  p90_duration_days: number;
  p90_completion_date: string;
  target_date_probability_pct: number;
  duration_distribution_samples: number[];
  histogram_bins?: Array<{
    bin_index: number;
    range_start: number;
    range_end: number;
    count: number;
    percentage: number;
  }>;
  top_uncertainty_contributors: Array<{
    task_id: string;
    task_name: string;
    average_simulated_delay_days: number;
    delay_sensitivity_index: number;
  }>;
  risk_simulation_notes: string;
}

export interface EngineeringRiskRecord {
  risk_id: string;
  category: string;
  title: string;
  description: string;
  likelihood: number;
  impact: number;
  severity_score: number;
  severity_tier: "LOW" | "MODERATE" | "HIGH" | "CRITICAL";
  evidence: string;
  source: string;
  provenance: string;
  confidence: number;
  mitigation_recommendation: string;
  residual_severity_tier: "LOW" | "MODERATE" | "HIGH" | "CRITICAL";
  responsible_review_role: string;
  review_status: string;
  is_geotechnical_unknown: boolean;
}

export interface EngineeringRiskRegister {
  scenario_id: string;
  parcel_id: string;
  risks: EngineeringRiskRecord[];
  critical_count: number;
  high_count: number;
  medium_count: number;
  low_count: number;
  overall_risk_index: number;
  soil_data_status: string;
  statutory_disclaimers: string[];
}

export interface ComprehensiveProjectPlanResponse {
  execution_id: string;
  scenario_id: string;
  parcel_id: string;
  typology: BuildingTypology;
  calendar_config: ProjectCalendarConfig;
  total_duration_working_days: number;
  total_duration_calendar_days: number;
  start_date: string;
  deterministic_completion_date: string;
  tasks: ScheduleTask[];
  critical_path_task_ids: string[];
  milestones: MilestoneRecord[];
  resource_timeline: ResourceUtilizationSnapshot[];
  cashflow_plan: ConstructionCashFlowPlan;
  delay_simulation: MonteCarloDelaySimulationResult;
  risk_register: EngineeringRiskRegister;
  provenance_hash: string;
  engine_version: string;
  created_at: string;
}

export async function fetchProjectPlanningHealth(): Promise<Record<string, any>> {
  const { data } = await api.get("/development/project/health");
  return data;
}

export async function generateProjectSchedule(request: {
  scenario_id: string;
  start_date?: string;
  working_days_per_week?: number;
  monsoon_buffer?: boolean;
  task_duration_overrides?: Record<string, number>;
  quality_tier?: string;
  soil_borehole_report_available?: boolean;
}): Promise<ComprehensiveProjectPlanResponse> {
  const { data } = await api.post<ComprehensiveProjectPlanResponse>(
    "/development/project/schedule",
    request
  );
  return data;
}

export async function solveCriticalPath(payload: {
  tasks: any;
}): Promise<{
  is_valid_dag: boolean;
  total_working_days: number;
  critical_path_task_ids: string[];
  tasks: Record<string, any>;
}> {
  const { data } = await api.post("/development/project/critical-path", payload);
  return data;
}

export async function fetchProjectResources(
  scenarioId: string
): Promise<ResourceUtilizationSnapshot[]> {
  const { data } = await api.post<ResourceUtilizationSnapshot[]>(
    `/development/project/resources?scenario_id=${encodeURIComponent(scenarioId)}`
  );
  return data;
}

export async function fetchProjectCashflow(
  scenarioId: string
): Promise<ConstructionCashFlowPlan> {
  const { data } = await api.post<ConstructionCashFlowPlan>(
    `/development/project/cashflow?scenario_id=${encodeURIComponent(scenarioId)}`
  );
  return data;
}

export async function runDelaySimulation(request: {
  scenario_id: string;
  simulation_runs?: number;
  random_seed?: number;
  target_completion_date?: string;
}): Promise<MonteCarloDelaySimulationResult> {
  const { data } = await api.post<MonteCarloDelaySimulationResult>(
    "/development/project/delay-simulation",
    request
  );
  return data;
}

export async function fetchProjectRisks(request: {
  scenario_id: string;
  parcel_id?: string;
  reviewer_role?: string;
  soil_borehole_report_available?: boolean;
}): Promise<EngineeringRiskRegister> {
  const { data } = await api.post<EngineeringRiskRegister>(
    "/development/project/risks",
    request
  );
  return data;
}

export async function compareProjectScenarios(request: {
  scenario_ids: string[];
  start_date?: string;
}): Promise<{
  scenarios_compared: number;
  scenarios: any[];
  ranking: any[];
  top_recommended_scenario?: string;
  fastest_scenario?: string;
  lowest_risk_scenario?: string;
  comparison_matrix: any[];
  insights: string[];
}> {
  const { data } = await api.post("/development/project/compare", request);
  return data;
}

export async function fetchProjectExecution(
  executionId: string
): Promise<ComprehensiveProjectPlanResponse> {
  const { data } = await api.get<ComprehensiveProjectPlanResponse>(
    `/development/project/executions/${encodeURIComponent(executionId)}`
  );
  return data;
}

export async function fetchLatestProjectExecutionForScenario(
  scenarioId: string
): Promise<ComprehensiveProjectPlanResponse> {
  const { data } = await api.get<ComprehensiveProjectPlanResponse>(
    `/development/project/executions/scenario/${encodeURIComponent(scenarioId)}`
  );
  return data;
}

export async function fetchProjectReport(request: {
  execution_id?: string;
  scenario_id?: string;
}): Promise<{
  execution_id: string;
  scenario_id: string;
  report_markdown: string;
  created_at: string;
}> {
  const { data } = await api.post("/development/project/report", request);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════
// PHASE 07.6 — SUSTAINABILITY & UNIFIED FEASIBILITY CLIENT FUNCTIONS
// ═══════════════════════════════════════════════════════════════════════

export type FeasibilityClassification =
  | "FEASIBLE_WITH_VERIFIED_INPUTS"
  | "CONDITIONALLY_FEASIBLE"
  | "INDICATIVE_FEASIBILITY_ONLY"
  | "REQUIRES_FURTHER_INVESTIGATION"
  | "BLOCKED_BY_VERIFIED_CONSTRAINTS"
  | "INSUFFICIENT_DATA";

export interface WaterSustainabilityProfile {
  estimated_occupancy: number;
  daily_water_demand_liters: number;
  domestic_water_demand_lpcd: number;
  flushing_water_demand_lpcd: number;
  annual_water_demand_kiloliters: number;
  annual_rainfall_mm: number;
  roof_catchment_area_sqm: number;
  runoff_coefficient: number;
  filtration_efficiency: number;
  annual_rainwater_harvesting_liters: number;
  annual_rainwater_harvesting_kl: number;
  rwh_offset_percentage: number;
  wastewater_generation_liters_day: number;
  stp_capacity_kld: number;
  treated_water_reuse_liters_day: number;
  net_freshwater_demand_liters_day: number;
  groundwater_dependency_risk: string;
  assumptions: string[];
}

export interface EnergySustainabilityProfile {
  energy_performance_index_kwh_sqm_year: number;
  annual_building_energy_demand_kwh: number;
  monthly_energy_demand_kwh: number;
  usable_rooftop_solar_area_sqm: number;
  solar_panel_efficiency_pct: number;
  annual_solar_insolation_kwh_sqm: number;
  system_performance_ratio: number;
  installed_solar_pv_capacity_kwp: number;
  annual_solar_pv_generation_kwh: number;
  renewable_energy_offset_pct: number;
  grid_energy_dependency_pct: number;
  annual_grid_electricity_kwh: number;
  assumptions: string[];
}

export interface GreenSpaceEnvironmentalProfile {
  gross_plot_area_sqm: number;
  open_space_provided_sqm: number;
  open_space_pct: number;
  mandatory_rg_required_sqm: number;
  rg_compliance: boolean;
  green_cover_pct: number;
  permeable_ground_area_sqm: number;
  tree_plantation_count: number;
  heat_island_mitigation_score: number;
  floodline_proximity_meters?: number | null;
  is_within_floodline_buffer: boolean;
  is_within_hill_slope_bdp: boolean;
  ecological_constraints: string[];
}

export interface ConstructionSustainabilityProfile {
  concrete_volume_cum: number;
  rebar_steel_tonnes: number;
  aac_blocks_cum: number;
  estimated_construction_waste_tonnes: number;
  waste_segregation_target_pct: number;
  recycled_aggregate_target_pct: number;
  regional_material_sourcing_pct: number;
  assumptions: string[];
}

export interface SustainabilityAssessmentResult {
  scenario_id: string;
  water_profile: WaterSustainabilityProfile;
  energy_profile: EnergySustainabilityProfile;
  greenspace_profile: GreenSpaceEnvironmentalProfile;
  construction_profile: ConstructionSustainabilityProfile;
  composite_sustainability_score: number;
  griha_indicative_rating: string;
  statutory_disclaimers: string[];
}

export interface EmissionFactorRecord {
  factor_id: string;
  material_or_fuel: string;
  emission_factor_value: number;
  unit: string;
  source_organization: string;
  source_document: string;
  effective_date: string;
  geographic_scope: string;
  system_boundary: string;
  provenance_tier: string;
  confidence: number;
}

export interface EnvironmentalImpactReport {
  scenario_id: string;
  embodied_carbon_tonnes_co2e: number;
  operational_carbon_annual_tonnes_co2e: number;
  water_lifecycle_carbon_annual_tonnes_co2e: number;
  construction_transport_carbon_tonnes_co2e: number;
  solar_offset_carbon_annual_tonnes_co2e: number;
  net_annual_operational_carbon_tonnes_co2e: number;
  lifecycle_50yr_carbon_tonnes_co2e: number;
  carbon_intensity_kg_co2e_per_sqm_bua: number;
  emission_factors_applied: EmissionFactorRecord[];
  statutory_disclaimers: string[];
}

export interface SustainabilityScenarioVariant {
  variant_id: string;
  name: string;
  description: string;
  water_demand_reduction_pct: number;
  rainwater_harvesting_kl: number;
  solar_pv_generation_kwh: number;
  grid_energy_offset_pct: number;
  carbon_reduction_pct: number;
  green_space_sqm: number;
  additional_capex_crore: number;
  annual_opex_savings_crore: number;
  simple_payback_years: number;
  composite_sustainability_score: number;
}

export interface FeasibilityDimensionResult {
  dimension_name: string;
  raw_metric: string;
  normalized_score: number;
  weight: number;
  weighted_score: number;
  is_fatal_constraint: boolean;
  is_blocked: boolean;
  blocker_reason?: string | null;
  data_confidence: number;
  provenance_status: string;
  remarks: string;
}

export interface DataCompletenessReport {
  completeness_index_pct: number;
  total_fields_evaluated: number;
  verified_official_count: number;
  verified_open_data_count: number;
  user_provided_count: number;
  estimated_count: number;
  synthetic_count: number;
  missing_unverified_count: number;
  critical_missing_fields: string[];
  quality_warnings: string[];
  required_investigations: string[];
}

export interface UnifiedFeasibilityAssessment {
  execution_id: string;
  parcel_id: string;
  scenario_id: string;
  typology: string;
  overall_classification: FeasibilityClassification;
  overall_feasibility_score: number;
  has_fatal_blockers: boolean;
  fatal_blockers: string[];
  conditional_requirements: string[];
  recommended_investigations: string[];
  dimensions: Record<string, FeasibilityDimensionResult>;
  regulatory_summary: Record<string, any>;
  development_capacity: Record<string, any>;
  cost_summary: Record<string, any>;
  schedule_summary: Record<string, any>;
  financial_summary: Record<string, any>;
  sustainability_profile: SustainabilityAssessmentResult;
  environmental_impact: EnvironmentalImpactReport;
  sustainability_scenarios: SustainabilityScenarioVariant[];
  data_completeness: DataCompletenessReport;
  provenance_hash: string;
  engine_version: string;
  created_at: string;
}

export interface ParetoTradeoffItem {
  scenario_id: string;
  scenario_name: string;
  total_investment_crore: number;
  projected_irr_pct: number;
  duration_working_days: number;
  sustainability_score: number;
  carbon_intensity_kg_sqm: number;
  is_pareto_efficient: boolean;
  dominated_by_scenarios: string[];
  tradeoff_summary: string;
}

export interface ParetoComparisonReport {
  scenarios_evaluated: number;
  pareto_efficient_count: number;
  efficient_scenario_ids: string[];
  tradeoff_items: ParetoTradeoffItem[];
  tradeoff_insights: string[];
}

export interface FeasibilityScoringConfig {
  weight_regulatory?: number;
  weight_capacity?: number;
  weight_infrastructure?: number;
  weight_engineering?: number;
  weight_construction_cost?: number;
  weight_financial_return?: number;
  weight_schedule_velocity?: number;
  weight_environmental?: number;
  weight_sustainability?: number;
}

export interface UnifiedFeasibilityRequest {
  scenario_id: string;
  parcel_id?: string;
  scoring_config?: FeasibilityScoringConfig;
  has_geotechnical_borehole_report?: boolean;
  custom_weights?: Record<string, number>;
}

export async function fetchSustainabilityHealth(): Promise<{
  status: string;
  phase: string;
  module: string;
  engines_active: string[];
}> {
  const { data } = await api.get("/development/sustainability/health");
  return data;
}

export async function analyzeSustainability(payload: {
  scenario_id: string;
  daily_water_consumption_lpcd?: number;
  annual_rainfall_mm?: number;
  solar_usable_roof_pct?: number;
}): Promise<SustainabilityAssessmentResult> {
  const { data } = await api.post<SustainabilityAssessmentResult>(
    "/development/sustainability/analyze",
    payload
  );
  return data;
}

export async function fetchSustainabilityScenarios(payload: {
  scenario_id: string;
  daily_water_consumption_lpcd?: number;
  annual_rainfall_mm?: number;
  solar_usable_roof_pct?: number;
}): Promise<SustainabilityScenarioVariant[]> {
  const { data } = await api.post<SustainabilityScenarioVariant[]>(
    "/development/sustainability/scenarios",
    payload
  );
  return data;
}

export async function analyzeEnvironmentalImpact(payload: {
  scenario_id: string;
  daily_water_consumption_lpcd?: number;
  annual_rainfall_mm?: number;
  solar_usable_roof_pct?: number;
}): Promise<EnvironmentalImpactReport> {
  const { data } = await api.post<EnvironmentalImpactReport>(
    "/development/environmental-impact",
    payload
  );
  return data;
}

export async function analyzeUnifiedFeasibility(
  request: UnifiedFeasibilityRequest
): Promise<UnifiedFeasibilityAssessment> {
  const { data } = await api.post<UnifiedFeasibilityAssessment>(
    "/development/feasibility/analyze",
    request
  );
  return data;
}

export async function scoreUnifiedFeasibility(
  request: UnifiedFeasibilityRequest
): Promise<{
  execution_id: string;
  scenario_id: string;
  overall_classification: FeasibilityClassification;
  overall_feasibility_score: number;
  has_fatal_blockers: boolean;
  dimensions: Record<string, FeasibilityDimensionResult>;
}> {
  const { data } = await api.post("/development/feasibility/score", request);
  return data;
}

export async function compareUnifiedFeasibility(payload: {
  scenario_ids: string[];
}): Promise<ParetoComparisonReport> {
  const { data } = await api.post<ParetoComparisonReport>(
    "/development/feasibility/compare",
    payload
  );
  return data;
}

export async function fetchParetoAnalysis(payload: {
  scenario_ids: string[];
}): Promise<ParetoComparisonReport> {
  const { data } = await api.post<ParetoComparisonReport>(
    "/development/feasibility/pareto",
    payload
  );
  return data;
}

export async function fetchFeasibilityExecution(
  executionId: string
): Promise<UnifiedFeasibilityAssessment> {
  const { data } = await api.get<UnifiedFeasibilityAssessment>(
    `/development/feasibility/executions/${encodeURIComponent(executionId)}`
  );
  return data;
}

export async function fetchLatestFeasibilityForScenario(
  scenarioId: string
): Promise<UnifiedFeasibilityAssessment> {
  const { data } = await api.get<UnifiedFeasibilityAssessment>(
    `/development/feasibility/executions/scenario/${encodeURIComponent(scenarioId)}`
  );
  return data;
}

export async function fetchFeasibilityReport(payload: {
  execution_id?: string;
  scenario_id?: string;
}): Promise<{
  execution_id: string;
  scenario_id: string;
  overall_classification: FeasibilityClassification;
  overall_feasibility_score: number;
  report_markdown: string;
  created_at: string;
}> {
  const { data } = await api.post("/development/feasibility/report", payload);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// QUANTUM-FIRST: INTERACTIVE LAND PORTFOLIO OPTIMIZATION TYPES & API
// ═══════════════════════════════════════════════════════════════════════════════

export interface CandidateParcelInput {
  id: string;
  name: string;
  cost_crore: number;
  expected_return_crore: number;
  area_acres?: number;
  zone_type?: string;
}

export interface IncompatibilityConstraintInput {
  parcel_a: string;
  parcel_b: string;
  reason?: string;
}

export interface LandPortfolioOptimizationRequest {
  candidate_parcels: CandidateParcelInput[];
  budget_crore: number;
  incompatibilities?: IncompatibilityConstraintInput[];
  qaoa_depth_p?: number;
  qaoa_shots?: number;
  optimizer_name?: string;
  include_classical?: boolean;
  seed?: number;
}

export interface SelectedParcelDetail {
  id: string;
  name: string;
  cost_crore: number;
  expected_return_crore: number;
  roi_percent: number;
  zone_type: string;
}

export interface PortfolioDecodedResult {
  selected_parcels: SelectedParcelDetail[];
  selected_indices: number[];
  total_cost_crore: number;
  total_expected_return_crore: number;
  net_profit_crore: number;
  roi_percent: number;
  budget_crore: number;
  budget_utilized_percent: number;
  is_budget_feasible: boolean;
  is_incompatibility_feasible: boolean;
  violations: string[];
}

export interface SolverComparisonEntry {
  solver_name: string;
  solver_type: string;
  optimal_bitstring: string;
  selected_parcel_names: string[];
  total_cost_crore: number;
  total_return_crore: number;
  objective_value: number;
  energy: number;
  is_feasible: boolean;
  runtime_ms: number;
  approximation_ratio: number;
}

export interface LandPortfolioOptimizationResponse {
  workflow_id: string;
  reproducibility_hash: string;
  timestamp: string;
  input_summary: {
    parcels_evaluated: number;
    budget_crore: number;
    incompatibilities_count: number;
    qubo_total_variables: number;
    slack_variables_count: number;
    total_workflow_runtime_ms: number;
  };
  qaoa_solution: PortfolioDecodedResult;
  qaoa_circuit_metrics: {
    circuit_depth_p: number;
    num_qubits: number;
    optimizer: string;
    shots: number;
    optimal_energy: number;
    qaoa_runtime_ms: number;
    optimal_angles: number[];
  };
  measurement_distribution: {
    bitstring: string;
    probability: number;
    is_optimal: boolean;
  }[];
  classical_comparisons: SolverComparisonEntry[];
  qubo_formulation: {
    variable_names: string[];
    num_variables: number;
    offset: number;
    q_matrix: number[][];
  };
  ising_formulation: {
    num_spins: number;
    offset_c0: number;
    pauli_terms_count: number;
    algebraic_equivalence_verified: boolean;
  };
  validation_report: {
    is_feasible: boolean;
    constraint_violations: Record<string, number>;
    max_constraint_violation: number;
    qubo_energy: number;
    ising_energy: number;
    energy_difference: number;
    energy_equivalence_valid: boolean;
    optimality_gap: number;
  };
}

/**
 * Executes Interactive Quantum Land Portfolio Optimization on Qiskit Aer simulator
 * with Exact Classical MILP and Simulated Annealing baselines.
 */
export async function optimizeLandPortfolio(
  req: LandPortfolioOptimizationRequest
): Promise<LandPortfolioOptimizationResponse> {
  const { data } = await api.post<LandPortfolioOptimizationResponse>(
    "/quantum-core/portfolio/optimize",
    req
  );
  return data;
}

// ═══════════════════════════════════════════════════════════════════════
// QUANTUM EXECUTION STUDIO TYPES & API CLIENT
// ═══════════════════════════════════════════════════════════════════════

export interface CircuitGateInstruction {
  step: number;
  gate: string;
  display_name: string;
  qubits: number[];
  clbits: number[];
  controls: number[];
  targets: number[];
  params: number[];
  is_controlled: boolean;
  description?: string;
}

export interface QubitWireInfo {
  id: number;
  label: string;
  initial_state: string;
}

export interface ClassicalBitWireInfo {
  id: number;
  label: string;
}

export interface TranspiledCircuitInfo {
  basis_gates: string[];
  depth: number;
  total_gates: number;
  two_qubit_gates: number;
  gate_counts: Record<string, number>;
  instructions: CircuitGateInstruction[];
  ascii_diagram: string;
  qasm: string;
}

export interface DeconstructedCircuitSchema {
  num_qubits: number;
  num_clbits: number;
  qubit_wires: QubitWireInfo[];
  clbit_wires: ClassicalBitWireInfo[];
  instructions: CircuitGateInstruction[];
  depth: number;
  total_gates: number;
  two_qubit_gates: number;
  gate_counts: Record<string, number>;
  qasm: string;
  ascii_diagram: string;
  transpiled?: TranspiledCircuitInfo | null;
}

export interface ComplexAmplitudeSchema {
  index: number;
  bitstring: string;
  ket: string;
  real: number;
  imag: number;
  magnitude: number;
  probability: number;
  phase_rad: number;
  phase_deg: number;
}

export interface ReducedQubitStateSchema {
  qubit_index: number;
  bloch_vector: { x: number; y: number; z: number; length: number };
  spherical_coords: { theta_rad: number; phi_rad: number };
  purity: number;
  state_classification: "PURE" | "MIXED" | "MAXIMALLY_MIXED";
  description: string;
  prob_0: number;
  prob_1: number;
  density_matrix: { real: number; imag: number }[][];
}

export interface QuantumStateSchema {
  is_statevector_computed: boolean;
  qubit_count: number;
  total_dimension: number;
  statevector_skipped_reason?: string | null;
  amplitudes: ComplexAmplitudeSchema[];
  top_states: ComplexAmplitudeSchema[];
  full_density_matrix_real?: number[][] | null;
  full_density_matrix_imag?: number[][] | null;
  reduced_states: ReducedQubitStateSchema[];
  von_neumann_entropy?: number | null;
  entanglement_concurrence?: number | null;
}

export interface ExecutionStageRecord {
  stage_id: number;
  name: string;
  description: string;
  status: "COMPLETED" | "SKIPPED" | "IN_PROGRESS";
  elapsed_ms: number;
  timestamp: string;
}

export interface OptimizerIterationStep {
  iteration: number;
  parameters: number[];
  parameter_labels: string[];
  energy: number;
  best_energy_so_far: number;
  runtime_ms: number;
}

export interface ExecutionMonitorSchema {
  execution_id: string;
  algorithm: string;
  backend: string;
  shots: number;
  num_qubits: number;
  circuit_depth: number;
  status: string;
  total_runtime_ms: number;
  stages: ExecutionStageRecord[];
  iterations_history: OptimizerIterationStep[];
  final_objective: number;
  best_bitstring: string;
}

export interface MeasurementOutcomeEntry {
  bitstring: string;
  count: number;
  probability: number;
  energy: number;
  is_feasible: boolean;
  rank: number;
}

export interface MeasurementAnalysisSchema {
  total_shots: number;
  unique_outcomes: number;
  most_frequent_outcome: string;
  most_frequent_probability: number;
  best_measured_outcome: string;
  best_measured_energy: number;
  best_feasible_outcome?: string | null;
  best_feasible_energy?: number | null;
  feasibility_percentage: number;
  infeasible_percentage: number;
  ground_state_probability?: number | null;
  distribution: MeasurementOutcomeEntry[];
  raw_counts: Record<string, number>;
}

export interface HamiltonianExplorerSchema {
  num_variables: number;
  variable_names: string[];
  qubo_matrix: Record<string, number>;
  ising_linear_terms: Record<string, number>;
  ising_quadratic_terms: Record<string, number>;
  ising_offset: number;
  pauli_string: string;
  expected_energy: number;
  ground_state_energy_exact?: number | null;
  optimality_gap?: number | null;
  energy_history: number[];
}

export interface NoiseChannelConfig {
  noise_type: string;
  error_probability: number;
  readout_error_rate: number;
  t1_ns: number;
  t2_ns: number;
  gate_time_ns: number;
}

export interface NoiseComparisonDistributionItem {
  bitstring: string;
  ideal_statevector_prob?: number | null;
  ideal_shot_prob: number;
  noisy_shot_prob: number;
  ideal_counts: number;
  noisy_counts: number;
}

export interface NoiseLaboratorySchema {
  noise_model_description: string;
  noise_config: NoiseChannelConfig;
  total_variation_distance: number;
  quantum_fidelity: number;
  purity_loss_percentage: number;
  ground_state_prob_ideal?: number | null;
  ground_state_prob_noisy?: number | null;
  side_by_side_distribution: NoiseComparisonDistributionItem[];
  hardware_disclaimer: string;
}

export interface IndustryProblemPresetSchema {
  preset_id: string;
  title: string;
  domain: string;
  description: string;
  num_variables: number;
  default_parameters: Record<string, any>;
  business_context: Record<string, any>;
}

export interface QuantumStudioExecutionRequest {
  problem_type?: string;
  preset_id?: string;
  algorithm?: string;
  qaoa_depth_p?: number;
  vqe_ansatz?: string;
  vqe_reps?: number;
  shots?: number;
  optimizer?: string;
  maxiter?: number;
  seed?: number;
  noise_config?: NoiseChannelConfig;
  enable_noise_comparison?: boolean;
  custom_circuit_ops?: Record<string, any>[];
  custom_qubo_matrix?: Record<string, number>;
  transpile_basis?: string[];
  num_qubits?: number;
  num_clbits?: number;
}

export interface QuantumStudioExecutionResponse {
  execution_id: string;
  problem_name: string;
  domain_label: string;
  timestamp: string;
  reproducibility_hash: string;
  circuit_explorer: DeconstructedCircuitSchema;
  state_explorer: QuantumStateSchema;
  execution_monitor: ExecutionMonitorSchema;
  measurement_explorer: MeasurementAnalysisSchema;
  hamiltonian_explorer: HamiltonianExplorerSchema;
  noise_laboratory?: NoiseLaboratorySchema | null;
  business_solution?: Record<string, any> | null;
  system_environment: Record<string, string>;
}

export async function fetchIndustryPresets(): Promise<IndustryProblemPresetSchema[]> {
  const { data } = await api.get<IndustryProblemPresetSchema[]>("/quantum-execution/industry-presets");
  return data;
}

export async function runQuantumStudioExecution(
  req: QuantumStudioExecutionRequest
): Promise<QuantumStudioExecutionResponse> {
  const { data } = await api.post<QuantumStudioExecutionResponse>("/quantum-execution/run", req);
  return data;
}

export async function fetchStudioExperiments(): Promise<any[]> {
  const { data } = await api.get<any[]>("/quantum-execution/experiments");
  return data;
}

export async function fetchStudioExperiment(executionId: string): Promise<any> {
  const { data } = await api.get<any>(`/quantum-execution/experiments/${encodeURIComponent(executionId)}`);
  return data;
}

export async function fetchStudioExperimentMarkdownReport(executionId: string): Promise<{ execution_id: string; markdown_report: string }> {
  const { data } = await api.get<{ execution_id: string; markdown_report: string }>(
    `/quantum-execution/reports/${encodeURIComponent(executionId)}/markdown`
  );
  return data;
}

export async function restoreStudioExperiment(executionId: string): Promise<QuantumStudioExecutionResponse> {
  const { data } = await api.get<QuantumStudioExecutionResponse>(
    `/quantum-execution/experiments/${encodeURIComponent(executionId)}/restore`
  );
  return data;
}

// ═══════════════════════════════════════════════════════════════════════
// QUANTUM RESEARCH LABORATORY (QX-03) API CONTRACTS
// ═══════════════════════════════════════════════════════════════════════

export interface ResearchGateSpec {
  id: string;
  name: string;
  category: "single_qubit" | "multi_qubit";
  num_qubits: number;
  is_parameterized: boolean;
  default_param?: number;
  param_names?: string[];
  symbol: string;
  latex: string;
  description: string;
  effect: string;
  matrix: { real: number; imag: number }[][];
}

export interface ResearchCircuitOperation {
  gate: string;
  targets: number[];
  controls?: number[];
  params?: number[];
  clbits?: number[];
}

export interface ResearchCircuitComposeRequest {
  num_qubits: number;
  num_clbits?: number;
  operations: ResearchCircuitOperation[];
}

export interface ResearchCircuitExecuteRequest {
  num_qubits: number;
  num_clbits?: number;
  operations: ResearchCircuitOperation[];
  shots?: number;
  seed?: number;
}

export interface StepByStepStateRecord {
  step_index: number;
  applied_gate: string;
  targets?: number[];
  description: string;
  state_analysis: QuantumStateSchema;
}

export async function fetchResearchGateCatalog(): Promise<ResearchGateSpec[]> {
  const { data } = await api.get<ResearchGateSpec[]>("/quantum-research/gates/catalog");
  return data;
}

export async function applyResearchGate(req: {
  gate_id: string;
  initial_basis?: string;
  param?: number;
}): Promise<any> {
  const { data } = await api.post<any>("/quantum-research/gates/apply", req);
  return data;
}

export interface QasmImportRequest {
  qasm_text: string;
  format_version?: string;
}

export interface QasmImportResponse {
  success: boolean;
  format_version: string;
  num_qubits: number;
  num_clbits: number;
  operations: ResearchCircuitOperation[];
  circuit: DeconstructedCircuitSchema & { qasm2?: string; qasm3?: string };
  warnings: string[];
}

export async function importResearchQasm(
  req: QasmImportRequest
): Promise<QasmImportResponse> {
  const { data } = await api.post<QasmImportResponse>("/quantum-research/circuits/import-qasm", req);
  return data;
}

export async function composeResearchCircuit(
  req: ResearchCircuitComposeRequest
): Promise<DeconstructedCircuitSchema & { qasm2?: string; qasm3?: string }> {
  const { data } = await api.post<any>("/quantum-research/circuits/compose", req);
  return data;
}

export async function executeResearchCircuit(
  req: ResearchCircuitExecuteRequest
): Promise<{
  circuit: DeconstructedCircuitSchema;
  state_analysis: QuantumStateSchema;
  measurements: MeasurementAnalysisSchema;
}> {
  const { data } = await api.post<any>("/quantum-research/circuits/execute", req);
  return data;
}

export async function fetchStepByStepEvolution(
  req: ResearchCircuitComposeRequest
): Promise<StepByStepStateRecord[]> {
  const { data } = await api.post<StepByStepStateRecord[]>("/quantum-research/circuits/step-by-step", req);
  return data;
}

export async function prepareResearchState(req: {
  prep_type: string;
  params: Record<string, any>;
}): Promise<{
  prep_type: string;
  description: string;
  circuit: DeconstructedCircuitSchema;
  state_analysis: QuantumStateSchema;
}> {
  const { data } = await api.post<any>("/quantum-research/states/prepare", req);
  return data;
}

export async function runResearchSuperposition(req: {
  qubit_count: number;
  shots: number;
}): Promise<any> {
  const { data } = await api.post<any>("/quantum-research/experiments/superposition", req);
  return data;
}

export async function runResearchEntanglement(req: {
  system_type: string;
}): Promise<any> {
  const { data } = await api.post<any>("/quantum-research/experiments/entanglement", req);
  return data;
}

export async function runResearchMeasurement(req: {
  state_type: string;
  basis: string;
  shots: number;
}): Promise<any> {
  const { data } = await api.post<any>("/quantum-research/experiments/measurement", req);
  return data;
}

export async function executeResearchAlgorithm(
  algorithm: string,
  params: Record<string, any>
): Promise<any> {
  const { data } = await api.post<any>(`/quantum-research/algorithms/${encodeURIComponent(algorithm)}/execute`, {
    params,
  });
  return data;
}

export async function fetchNotebookExperiments(): Promise<any[]> {
  const { data } = await api.get<any[]>("/quantum-research/notebook/experiments");
  return data;
}

export async function saveNotebookExperiment(req: {
  title: string;
  hypothesis: string;
  experiment_type: string;
  circuit_ops: ResearchCircuitOperation[];
  num_qubits: number;
  results_data: Record<string, any>;
  observations?: string;
}): Promise<any> {
  const { data } = await api.post<any>("/quantum-research/notebook/experiments", req);
  return data;
}

export async function fetchNotebookExperiment(experimentId: string): Promise<any> {
  const { data } = await api.get<any>(`/quantum-research/notebook/experiments/${encodeURIComponent(experimentId)}`);
  return data;
}

export async function fetchNotebookReportMarkdown(
  experimentId: string
): Promise<{ experiment_id: string; markdown_report: string }> {
  const { data } = await api.get<{ experiment_id: string; markdown_report: string }>(
    `/quantum-research/notebook/reports/${encodeURIComponent(experimentId)}/markdown`
  );
  return data;
}

export async function sendCircuitToStudio(req: {
  num_qubits?: number;
  num_clbits?: number;
  operations?: ResearchCircuitOperation[];
  qaoa_depth_p?: number;
  preset_id?: string;
}): Promise<{ status: string; redirect_url: string; studio_params: any; message: string }> {
  const { data } = await api.post<any>("/quantum-research/bridge/send-to-studio", req);
  return data;
}

// ═══════════════════════════════════════════════════════════════════════════════
// QX-04 QUANTUM BENCHMARK CENTER APIS
// ═══════════════════════════════════════════════════════════════════════════════

export interface BenchmarkProblemType {
  type: string;
  name: string;
  description: string;
  min_variables: number;
  max_variables: number;
  default_variables: number;
}

export interface BenchmarkHamiltonian {
  id: string;
  name: string;
  qubits: number;
  pauli_terms: [string, number][];
  description: string;
}

export interface BenchmarkQMLDataset {
  id: string;
  name: string;
  features: number;
  samples: number;
  description: string;
}

export interface SolverResult {
  solver_type: string;
  solver_name: string;
  category: string;
  success: boolean;
  optimal_bitstring?: string;
  energy?: number;
  objective_value?: number;
  optimality_gap?: number | null;
  approximation_ratio?: number | null;
  runtime_ms: number;
  is_feasible?: boolean;
  circuit_depth?: number;
  qubit_count?: number;
  two_qubit_gates?: number;
  shots?: number;
  iterations?: number;
  hardware_mode?: string;
  error?: string;
}

export interface AlgorithmComparisonResponse {
  benchmark_id: string;
  problem_metadata: Record<string, any>;
  problem_type: string;
  num_variables: number;
  ground_truth_reference: {
    ground_energy: number | null;
    ground_bitstring: string | null;
    solver: string;
    is_exact_optimum: boolean;
  };
  results: SolverResult[];
  best_solver: string;
  fastest_solver: string;
  total_benchmark_time_ms: number;
  disclaimer: string;
  reproducibility_hash?: string;
}

export interface QAOADepthStudyResponse {
  study_id: string;
  problem_metadata: Record<string, any>;
  problem_type: string;
  num_variables: number;
  ground_truth: {
    ground_energy: number | null;
    ground_bitstring: string | null;
  };
  depth_comparisons: Array<{
    depth_p: number;
    circuit_depth: number;
    cnot_gates_per_layer: number;
    mean_energy: number;
    std_energy: number;
    best_energy: number;
    mean_approximation_ratio: number;
    mean_optimal_solution_probability: number;
    feasibility_rate: number;
    mean_runtime_ms: number;
    runs_count: number;
  }>;
  convergence_trajectories: Record<string, any[]>;
  elapsed_total_ms: number;
  disclaimer: string;
  reproducibility_hash?: string;
}

export interface VQEBenchmarkResponse {
  benchmark_id: string;
  hamiltonian: {
    id: string;
    name: string;
    num_qubits: number;
    pauli_terms: Array<{ pauli: string; weight: number }>;
    all_eigenvalues: number[];
  };
  exact_classical_ground_truth: {
    ground_energy: number;
    solver: string;
  };
  vqe_results: {
    ansatz_type: string;
    reps: number;
    num_parameters: number;
    circuit_depth: number;
    two_qubit_gates: number;
    final_energy: number;
    absolute_energy_error: number;
    relative_energy_error_pct: number;
    state_fidelity: number;
    evaluations_count: number;
    optimizer: string;
    converged: boolean;
  };
  convergence_trajectory: Array<{
    iteration: number;
    energy: number;
    error: number;
  }>;
  elapsed_ms: number;
  disclaimer: string;
  reproducibility_hash?: string;
}

export interface QMLBenchmarkResponse {
  benchmark_id: string;
  dataset_info: Record<string, any>;
  split_info: {
    train_samples: number;
    test_samples: number;
    num_features: number;
    zero_data_leakage_verified: boolean;
  };
  models: Array<{
    model_name: string;
    category: string;
    test_accuracy: number;
    test_f1_macro: number;
    train_latency_ms: number;
    inference_latency_ms: number;
    circuit_evaluations: number;
    qubit_count: number;
    ansatz_type?: string;
    kernel_type?: string;
    optimizer?: string;
  }>;
  best_accuracy_model: string;
  fastest_training_model: string;
  elapsed_ms: number;
  disclaimer: string;
  reproducibility_hash?: string;
}

export interface CircuitScalingResponse {
  scaling_benchmark_id: string;
  qubit_scaling: Array<{
    qubit_count: number;
    circuit_depth: number;
    total_gates: number;
    two_qubit_gates: number;
    statevector_memory_bytes: number;
    statevector_memory_kb: number;
    statevector_sim_ms: number;
  }>;
  depth_scaling: Array<{
    layers_p: number;
    circuit_depth: number;
    total_gates: number;
    two_qubit_gates: number;
    simulation_time_ms: number;
  }>;
  shot_scaling: Array<{
    shots: number;
    simulation_time_ms: number;
    theoretical_sampling_std: number;
    empirical_sampling_std: number;
    variance_ratio: number;
  }>;
  classical_simulator_limits: {
    max_feasible_statevector_qubits_local: number;
    memory_at_24_qubits: string;
    memory_at_30_qubits: string;
    note: string;
  };
  elapsed_ms: number;
}

export interface NoiseBenchmarkResponse {
  noise_benchmark_id: string;
  problem_type: string;
  num_qubits: number;
  qaoa_depth: number;
  shots: number;
  ideal_noiseless_energy: number;
  noise_levels: Array<{
    depolarizing_error_rate: number;
    readout_error_rate: number;
    total_variation_distance: number;
    distribution_fidelity: number;
    ideal_energy: number;
    noisy_energy: number;
    energy_shift: number;
    relative_energy_degradation_pct: number;
  }>;
  elapsed_ms: number;
  disclaimer: string;
}

export interface StatisticalAnalysisResponse {
  analysis_id: string;
  problem_type: string;
  num_variables: number;
  seeds_evaluated: number[];
  summaries: Array<{
    solver_name: string;
    count: number;
    mean?: number;
    median?: number;
    std?: number;
    variance?: number;
    min?: number;
    max?: number;
    ci_95_low?: number;
    ci_95_high?: number;
    raw_values?: number[];
  }>;
  paired_hypothesis_tests: Record<string, any>;
  elapsed_ms: number;
  disclaimer: string;
}

export interface BenchmarkExperimentRecord {
  experiment_id: string;
  benchmark_type: string;
  problem_type: string;
  num_variables: number;
  best_solver: string;
  reproducibility_hash: string;
  saved_at: string;
}

export async function fetchBenchmarkHealth(): Promise<any> {
  const { data } = await api.get<any>("/quantum-benchmark/health");
  return data;
}

export async function fetchBenchmarkProblemTypes(): Promise<BenchmarkProblemType[]> {
  const { data } = await api.get<BenchmarkProblemType[]>("/quantum-benchmark/problem-types");
  return data;
}

export async function fetchBenchmarkHamiltonians(): Promise<BenchmarkHamiltonian[]> {
  const { data } = await api.get<BenchmarkHamiltonian[]>("/quantum-benchmark/hamiltonians");
  return data;
}

export async function fetchBenchmarkQMLDatasets(): Promise<BenchmarkQMLDataset[]> {
  const { data } = await api.get<BenchmarkQMLDataset[]>("/quantum-benchmark/qml-datasets");
  return data;
}

export async function runAlgorithmComparison(payload: {
  problem_type?: string;
  n_variables?: number;
  qaoa_depth?: number;
  shots?: number;
  seed?: number;
  optimizer_name?: string;
  maxiter?: number;
}): Promise<AlgorithmComparisonResponse> {
  const { data } = await api.post<AlgorithmComparisonResponse>("/quantum-benchmark/run-comparison", {
    problem_type: payload.problem_type ?? "max_cut",
    n_variables: payload.n_variables ?? 6,
    qaoa_depth: payload.qaoa_depth ?? 1,
    shots: payload.shots ?? 2048,
    seed: payload.seed ?? 42,
    optimizer_name: payload.optimizer_name ?? "COBYLA",
    maxiter: payload.maxiter ?? 40,
  });
  return data;
}

export async function runBenchmarkQAOADepthStudy(payload: {
  problem_type?: string;
  n_variables?: number;
  depths?: number[];
  shots?: number;
  optimizer_name?: string;
  maxiter?: number;
  seeds?: number[];
}): Promise<QAOADepthStudyResponse> {
  const { data } = await api.post<QAOADepthStudyResponse>("/quantum-benchmark/qaoa-depth-study", {
    problem_type: payload.problem_type ?? "max_cut",
    n_variables: payload.n_variables ?? 6,
    depths: payload.depths ?? [1, 2, 3],
    shots: payload.shots ?? 2048,
    optimizer_name: payload.optimizer_name ?? "COBYLA",
    maxiter: payload.maxiter ?? 40,
    seeds: payload.seeds ?? [42, 123],
  });
  return data;
}

export async function runVQEExactBenchmark(payload: {
  hamiltonian_id?: string;
  ansatz_type?: string;
  reps?: number;
  shots?: number;
  optimizer_name?: string;
  maxiter?: number;
  seed?: number;
}): Promise<VQEBenchmarkResponse> {
  const { data } = await api.post<VQEBenchmarkResponse>("/quantum-benchmark/vqe-exact", {
    hamiltonian_id: payload.hamiltonian_id ?? "two_qubit_ising",
    ansatz_type: payload.ansatz_type ?? "RealAmplitudes",
    reps: payload.reps ?? 1,
    shots: payload.shots ?? 2048,
    optimizer_name: payload.optimizer_name ?? "COBYLA",
    maxiter: payload.maxiter ?? 50,
    seed: payload.seed ?? 42,
  });
  return data;
}

export async function runQMLComparison(payload: {
  dataset_id?: string;
  test_size?: number;
  seed?: number;
}): Promise<QMLBenchmarkResponse> {
  const { data } = await api.post<QMLBenchmarkResponse>("/quantum-benchmark/qml-comparison", {
    dataset_id: payload.dataset_id ?? "iris_binary",
    test_size: payload.test_size ?? 0.25,
    seed: payload.seed ?? 42,
  });
  return data;
}

export async function runCircuitScalingBenchmark(payload: {
  qubits?: number[];
  depths?: number[];
  shots?: number[];
}): Promise<CircuitScalingResponse> {
  const { data } = await api.post<CircuitScalingResponse>("/quantum-benchmark/circuit-scaling", payload);
  return data;
}

export async function runNoiseBenchmark(payload: {
  problem_type?: string;
  n_variables?: number;
  qaoa_depth?: number;
  depolarizing_rates?: number[];
  readout_error_rate?: number;
  shots?: number;
  seed?: number;
}): Promise<NoiseBenchmarkResponse> {
  const { data } = await api.post<NoiseBenchmarkResponse>("/quantum-benchmark/noise-benchmark", {
    problem_type: payload.problem_type ?? "max_cut",
    n_variables: payload.n_variables ?? 4,
    qaoa_depth: payload.qaoa_depth ?? 1,
    depolarizing_rates: payload.depolarizing_rates ?? [0.001, 0.01, 0.05, 0.1],
    readout_error_rate: payload.readout_error_rate ?? 0.03,
    shots: payload.shots ?? 4096,
    seed: payload.seed ?? 42,
  });
  return data;
}

export async function runStatisticalAnalysis(payload: {
  problem_type?: string;
  n_variables?: number;
  seeds?: number[];
  shots?: number;
  optimizer_name?: string;
}): Promise<StatisticalAnalysisResponse> {
  const { data } = await api.post<StatisticalAnalysisResponse>("/quantum-benchmark/statistical-analysis", {
    problem_type: payload.problem_type ?? "max_cut",
    n_variables: payload.n_variables ?? 6,
    seeds: payload.seeds ?? [42, 123, 456, 789, 999],
    shots: payload.shots ?? 2048,
    optimizer_name: payload.optimizer_name ?? "COBYLA",
  });
  return data;
}

export async function fetchBenchmarkExperiments(
  limit: number = 50,
  problemType?: string
): Promise<BenchmarkExperimentRecord[]> {
  const params: Record<string, any> = { limit };
  if (problemType) params.problem_type = problemType;
  const { data } = await api.get<BenchmarkExperimentRecord[]>("/quantum-benchmark/experiments", { params });
  return data;
}

export async function fetchBenchmarkExperiment(experimentId: string): Promise<any> {
  const { data } = await api.get<any>(`/quantum-benchmark/experiments/${encodeURIComponent(experimentId)}`);
  return data;
}

export async function deleteBenchmarkExperiment(experimentId: string): Promise<any> {
  const { data } = await api.delete<any>(`/quantum-benchmark/experiments/${encodeURIComponent(experimentId)}`);
  return data;
}

export async function fetchBenchmarkReportMarkdown(
  experimentId: string
): Promise<{ experiment_id: string; markdown: string }> {
  const { data } = await api.get<{ experiment_id: string; markdown: string }>(
    `/quantum-benchmark/experiments/${encodeURIComponent(experimentId)}/report`
  );
  return data;
}

// ═══════════════════════════════════════════════════════════════════════
// QUANTUM FACILITY LOCATION & RESOURCE ALLOCATION APIS
// ═══════════════════════════════════════════════════════════════════════

export interface FacilityLocationCandidateInput {
  id: string;
  name: string;
  lat: number;
  lng: number;
  opening_cost: number;
  capacity?: number;
}

export interface FacilityLocationDemandInput {
  id: string;
  name: string;
  lat: number;
  lng: number;
  demand: number;
}

export interface QuantumFacilityLocationRequest {
  problem_name?: string;
  formulation?: "full_p_median" | "spatial_surrogate";
  candidate_facilities: FacilityLocationCandidateInput[];
  demand_points: FacilityLocationDemandInput[];
  max_facilities_to_open?: number;
  assignment_cost_multiplier?: number;
  redundancy_radius_km?: number;
  capacity_enabled?: boolean;
  solvers?: string[];
  qaoa_depth_p?: number;
  shots?: number;
  seed?: number;
}

export interface QuantumFacilityLocationSolverResult {
  solver: string;
  solver_type: string;
  optimal_bitstring: string;
  selected_facility_ids: string[];
  selected_facility_names: string[];
  total_opening_cost: number;
  total_demand_weighted_distance_km: number;
  total_transport_cost?: number;
  total_cost: number;
  objective_value: number;
  is_feasible: boolean;
  cardinality_violation: number;
  unassigned_demands_count?: number;
  closed_facility_assignments_count?: number;
  capacity_violation?: number;
  runtime_ms: number;
  approximation_ratio?: number | null;
  demand_assignments?: Array<any>;
  facility_utilizations?: Array<any>;
  hardware_disclaimer: string;
}

export interface QuantumFacilityLocationResponse {
  optimization_id: string;
  problem_name: string;
  formulation?: string;
  num_candidates: number;
  num_demands: number;
  num_variables?: number;
  k_facilities: number;
  reproducibility_hash: string;
  solvers_evaluated: QuantumFacilityLocationSolverResult[];
  best_solver: string;
  best_solution: QuantumFacilityLocationSolverResult;
  selected_facilities: Array<{
    id: string;
    name: string;
    lat: number;
    lng: number;
    opening_cost: number;
    capacity?: number;
    status: string;
  }>;
  demand_allocations: Array<{
    demand_id: string;
    demand_name: string;
    demand_weight?: number;
    assigned_facility_id: string;
    assigned_facility_name: string;
    distance_km: number;
    transport_cost?: number;
    demand_cost?: number;
    status?: string;
  }>;
  facility_utilizations?: Array<{
    facility_id: string;
    facility_name: string;
    is_open: boolean;
    total_demand_load: number;
    capacity?: number;
    utilization_pct?: number;
    capacity_breached: boolean;
    assigned_demands_count?: number;
  }>;
  objective_breakdown?: {
    total_opening_cost?: number;
    total_transport_cost?: number;
    total_cost?: number;
    objective_energy?: number;
    qubo_variables?: number;
    formulation?: string;
  };
  simulation_disclaimer: string;
  created_at: string;
  execution_duration_sec: number;
}

export interface ResourceAllocationTaskInput {
  id: string;
  name: string;
  required_skill: string;
  duration_hours: number;
  priority_weight?: number;
}

export interface ResourceAllocationResourceInput {
  id: string;
  name: string;
  skill: string;
  hourly_rate: number;
  capacity_hours: number;
}

export interface QuantumResourceAllocationRequest {
  problem_name?: string;
  tasks: ResourceAllocationTaskInput[];
  resources: ResourceAllocationResourceInput[];
  collision_penalty?: number;
  solvers?: string[];
  qaoa_depth_p?: number;
  shots?: number;
  seed?: number;
}

export interface QuantumResourceAllocationSolverResult {
  solver: string;
  solver_type: string;
  optimal_bitstring: string;
  assigned_tasks_count: number;
  total_cost: number;
  objective_value: number;
  is_feasible: boolean;
  unassigned_tasks_count: number;
  overallocated_resources_count: number;
  runtime_ms: number;
  approximation_ratio?: number | null;
  hardware_disclaimer: string;
}

export interface QuantumResourceAllocationResponse {
  optimization_id: string;
  problem_name: string;
  num_tasks: number;
  num_resources: number;
  num_variables: number;
  reproducibility_hash: string;
  solvers_evaluated: QuantumResourceAllocationSolverResult[];
  best_solver: string;
  best_solution: QuantumResourceAllocationSolverResult;
  task_assignments: Array<{
    task_id: string;
    task_name: string;
    assigned_resource_id: string | null;
    assigned_resource_name: string;
    duration_hours: number;
    hourly_rate: number;
    task_cost: number;
    status: string;
  }>;
  resource_utilization: Array<{
    resource_id: string;
    resource_name: string;
    skill: string;
    hours_assigned: number;
    capacity_hours: number;
    utilization_pct: number;
    is_overallocated: boolean;
  }>;
  simulation_disclaimer: string;
  created_at: string;
  execution_duration_sec: number;
}

export interface QuantumSolverComparisonRequest {
  problem_type: string;
  parameters?: Record<string, any>;
  qaoa_depth_p?: number;
  shots?: number;
  seed?: number;
}

export async function optimizeQuantumFacilityLocation(
  payload: QuantumFacilityLocationRequest
): Promise<QuantumFacilityLocationResponse> {
  const { data } = await api.post<QuantumFacilityLocationResponse>(
    "/quantum/optimization/facility-location",
    payload
  );
  return data;
}

export async function optimizeQuantumResourceAllocation(
  payload: QuantumResourceAllocationRequest
): Promise<QuantumResourceAllocationResponse> {
  const { data } = await api.post<QuantumResourceAllocationResponse>(
    "/quantum/optimization/resource-allocation",
    payload
  );
  return data;
}

export async function compareQuantumSolvers(
  payload: QuantumSolverComparisonRequest
): Promise<any> {
  const { data } = await api.post<any>("/quantum/optimization/solver-comparison", payload);
  return data;
}

export async function fetchQuantumOptimizationExperiments(limit: number = 50): Promise<any[]> {
  const { data } = await api.get<any[]>("/quantum/optimization/experiments", { params: { limit } });
  return data;
}

export async function fetchQuantumOptimizationExperiment(experimentId: string): Promise<any> {
  const { data } = await api.get<any>(`/quantum/optimization/experiments/${encodeURIComponent(experimentId)}`);
  return data;
}

export default api;
