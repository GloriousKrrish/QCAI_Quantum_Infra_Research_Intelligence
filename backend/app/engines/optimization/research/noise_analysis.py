"""
noise_analysis.py - Quantum Noise Channel & Environmental Degradation Analyzer.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Simulates physical quantum noise channels (depolarizing, bit-flip, phase-flip, readout)
on QAOA circuits to quantify environmental susceptibility and decoherence limits.

Scientific Protocol:
  1. Optimize QAOA parameters (gamma*, beta*) under ideal noiseless statevector simulation.
  2. Synthesize parameterized circuits and freeze optimal angles.
  3. Inject controlled Qiskit Aer noise models into AerSimulator.
  4. Measure ground-state population loss, expected energy elevation, and feasibility degradation.
  5. Identify critical error threshold where quantum ground-state capture drops below 50%.
"""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Optional, Tuple, Any
import numpy as np

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, pauli_error, ReadoutError

from ..qubo.qubo_model import QUBOModel
from ..qubo.qubo_ising_converter import QUBOToIsingConverter
from ..classical.milp_solver import HiGHSMILPSolver
from ..classical.brute_force_solver import BruteForceSolver
from ..quantum.qaoa_engine import QAOAEngine
from ..quantum.qaoa_circuit_builder import QAOACircuitBuilder
from ..quantum.measurement_decoder import MeasurementDecoder
from .config import OptimizationNoiseConfig, OptimizationNoiseType
from .schemas import OptimizationNoiseResponse, NoiseDegradationRecord
from .instance_generator import ControlledProblemGenerator, ControlledInstance


class OptimizationNoiseAnalyzer:
    """
    Evaluates QAOA circuit resilience under realistic simulated quantum noise channels.
    """

    @classmethod
    def _build_aer_noise_model(cls, noise_type: str, strength: float) -> Optional[NoiseModel]:
        """Constructs calibrated Qiskit Aer NoiseModel for the specified channel."""
        if strength <= 1e-6:
            return None

        nm = NoiseModel()
        nt = noise_type.lower()
        p = float(min(0.4, max(1e-5, strength)))

        if "depolarizing" in nt:
            err1 = depolarizing_error(p, 1)
            err2 = depolarizing_error(min(0.4, p * 2.0), 2)
            nm.add_all_qubit_quantum_error(err1, ["rz", "rx", "h"])
            nm.add_all_qubit_quantum_error(err2, ["rzz", "cx"])

        elif "bit_flip" in nt:
            err_x = pauli_error([("X", p), ("I", 1.0 - p)])
            nm.add_all_qubit_quantum_error(err_x, ["rz", "rx", "h"])

        elif "phase_flip" in nt:
            err_z = pauli_error([("Z", p), ("I", 1.0 - p)])
            nm.add_all_qubit_quantum_error(err_z, ["rz", "rx", "h"])

        elif "readout" in nt:
            ro = ReadoutError([[1.0 - p, p], [p, 1.0 - p]])
            nm.add_all_qubit_readout_error(ro)

        return nm

    @classmethod
    def analyze_noise(
        cls,
        config: Optional[OptimizationNoiseConfig] = None,
        instance: Optional[ControlledInstance] = None,
    ) -> OptimizationNoiseResponse:
        cfg = config or OptimizationNoiseConfig()
        exp_id = f"opt_noise_{uuid.uuid4().hex[:8]}"

        inst = instance or ControlledProblemGenerator.generate(
            problem_type=cfg.problem_type,
            n_variables=cfg.n_variables,
            seed=cfg.seed,
        )
        qubo = inst.qubo
        n = qubo.num_variables
        p = cfg.qaoa_depth

        # 1. Establish ground truth
        exact_ground_bstr = ""
        exact_ground_energy = 0.0

        if n <= 14:
            bf = BruteForceSolver(max_variables=14)
            bf_sol = bf.solve(qubo)
            exact_ground_bstr = bf_sol.ground_bitstring
            exact_ground_energy = bf_sol.ground_energy
        else:
            milp = HiGHSMILPSolver()
            milp_sol = milp.solve(qubo)
            exact_ground_bstr = milp_sol.optimal_bitstring
            exact_ground_energy = milp_sol.optimal_energy

        # 2. Find optimal parameters (gammas*, betas*) under ideal noiseless conditions
        ideal_engine = QAOAEngine(
            depth_p=p,
            shots=cfg.shots,
            maxiter=35,
            seed=cfg.seed,
        )
        ideal_sol = ideal_engine.solve(qubo, known_ground_energy=exact_ground_energy)
        ideal_expected_energy = float(ideal_sol.expected_energy)
        ideal_gs_prob = float(ideal_sol.ground_state_probability)
        opt_gammas = ideal_sol.optimal_gammas
        opt_betas = ideal_sol.optimal_betas

        # 3. Build bound circuit with measurements
        ising_model = QUBOToIsingConverter.convert(qubo)
        builder = QAOACircuitBuilder(ising_model=ising_model, depth_p=p)
        bound_meas_qc = builder.build_bound_circuit(opt_gammas, opt_betas, with_measurements=True)
        decoder = MeasurementDecoder(qubo)

        evaluations: List[NoiseDegradationRecord] = []
        critical_threshold = cfg.noise_strengths[-1]
        threshold_found = False

        # 4. Evaluate across noise channels and strengths
        for noise_type_key in cfg.noise_types:
            noise_type_str = noise_type_key.value if hasattr(noise_type_key, "value") else str(noise_type_key)

            for strength in cfg.noise_strengths:
                nm = cls._build_aer_noise_model(noise_type_str, strength)

                if nm is not None:
                    sim = AerSimulator(noise_model=nm, seed_simulator=cfg.seed)
                else:
                    sim = AerSimulator(seed_simulator=cfg.seed)

                job = sim.run(bound_meas_qc, shots=cfg.shots)
                result = job.result()
                raw_counts = result.get_counts()

                decoded = decoder.decode_counts(raw_counts, ground_state_energy=exact_ground_energy)

                best_e = float(decoded.best_energy)
                exp_e = float(decoded.expected_energy)

                # Ground state probability
                gs_counts = 0
                for bstr, cnt in raw_counts.items():
                    clean_bstr = bstr.replace(" ", "")[::-1]
                    if clean_bstr == exact_ground_bstr:
                        gs_counts += cnt
                gs_prob = float(gs_counts / max(1, cfg.shots))

                # Feasible fraction
                feasible_cnt = 0
                for bstr, cnt in raw_counts.items():
                    clean_bstr = bstr.replace(" ", "")[::-1]
                    if inst.check_feasibility(clean_bstr)[0]:
                        feasible_cnt += cnt
                feas_prob = float(feasible_cnt / max(1, cfg.shots))

                prob_deg = float(max(0.0, ideal_gs_prob - gs_prob))
                e_deg = float(exp_e - ideal_expected_energy)

                # Critical threshold detection (ground state drops below 50% of ideal)
                if not threshold_found and strength > 0.0 and gs_prob < (0.50 * ideal_gs_prob):
                    critical_threshold = strength
                    threshold_found = True

                evaluations.append(
                    NoiseDegradationRecord(
                        noise_type=noise_type_str,
                        noise_strength=float(strength),
                        best_sampled_energy=round(best_e, 6),
                        expected_energy=round(exp_e, 6),
                        ground_state_probability=round(gs_prob, 4),
                        ground_state_probability_degradation=round(prob_deg, 4),
                        energy_degradation=round(e_deg, 6),
                        feasible_probability=round(feas_prob, 4),
                    )
                )

        # 5. Robustness classification
        max_strength_evals = [e for e in evaluations if e.noise_strength == max(cfg.noise_strengths)]
        mean_gs_drop = float(np.mean([e.ground_state_probability_degradation for e in max_strength_evals])) if max_strength_evals else 0.0

        if mean_gs_drop < 0.10:
            robustness = "ROBUST"
        elif mean_gs_drop < 0.25:
            robustness = "MODERATELY_ROBUST"
        else:
            robustness = "HIGHLY_FRAGILE"

        summary = (
            f"Noise robustness study evaluated {len(evaluations)} configurations across noise types "
            f"{[t.value if hasattr(t, 'value') else str(t) for t in cfg.noise_types]} (depth p={p}, N={n}). "
            f"Ideal ground state probability is {ideal_gs_prob:.3f}. "
            f"Under maximum noise ({max(cfg.noise_strengths)}), ground state retention drops by {mean_gs_drop:.3f}. "
            f"Critical degradation threshold estimated at noise strength epsilon ~ {critical_threshold:.3f}. "
            f"Overall noise resilience classified as: {robustness}."
        )

        return OptimizationNoiseResponse(
            experiment_id=exp_id,
            problem_type=inst.problem_type.value if hasattr(inst.problem_type, "value") else str(inst.problem_type),
            n_variables=n,
            ideal_ground_probability=round(ideal_gs_prob, 4),
            ideal_expected_energy=round(ideal_expected_energy, 6),
            evaluations=evaluations,
            critical_noise_threshold=round(critical_threshold, 4),
            robustness_rating=robustness,
            scientific_summary=summary,
        )

