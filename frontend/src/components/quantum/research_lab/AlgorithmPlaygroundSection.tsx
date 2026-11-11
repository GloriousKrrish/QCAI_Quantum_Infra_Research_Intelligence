import React, { useState, useEffect } from "react";
import {
  Cpu,
  Play,
  RotateCcw,
  Sparkles,
  Layers,
  Activity,
  CheckCircle2,
  Info,
  Zap,
  ArrowRight,
  TrendingUp,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import { executeResearchAlgorithm } from "../../../lib/api";

export default function AlgorithmPlaygroundSection() {
  const [selectedAlgo, setSelectedAlgo] = useState<string>("grover");

  // Algorithm specific input states
  // Grover
  const [groverQubits, setGroverQubits] = useState<number>(2);
  const [groverMarked, setGroverMarked] = useState<string>("11");

  // Deutsch-Jozsa
  const [djQubits, setDjQubits] = useState<number>(3);
  const [djOracle, setDjOracle] = useState<string>("balanced");

  // Bernstein-Vazirani
  const [bvSecret, setBvSecret] = useState<string>("101");

  // Teleportation
  const [tpTheta, setTpTheta] = useState<number>(1.047);
  const [tpPhi, setTpPhi] = useState<number>(0.785);

  // Superdense coding
  const [sdBits, setSdBits] = useState<string>("10");

  // QFT
  const [qftQubits, setQftQubits] = useState<number>(3);

  // QPE
  const [qpePhase, setQpePhase] = useState<number>(0.375);

  // VQE
  const [vqeTheta, setVqeTheta] = useState<number>(0.7854);

  // Execution state
  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<any>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleExecute = async () => {
    try {
      setLoading(true);
      setErrorMsg(null);

      const params: Record<string, any> = {};
      if (selectedAlgo === "grover") {
        params.num_qubits = groverQubits;
        params.marked_state = groverMarked;
      } else if (selectedAlgo === "deutsch_jozsa") {
        params.num_qubits = djQubits;
        params.oracle_type = djOracle;
      } else if (selectedAlgo === "bernstein_vazirani") {
        params.secret_string = bvSecret;
      } else if (selectedAlgo === "teleportation") {
        params.theta = tpTheta;
        params.phi = tpPhi;
      } else if (selectedAlgo === "superdense_coding") {
        params.classical_bits = sdBits;
      } else if (selectedAlgo === "qft") {
        params.num_qubits = qftQubits;
      } else if (selectedAlgo === "qpe") {
        params.phase = qpePhase;
      } else if (selectedAlgo === "vqe") {
        params.ansatz_theta = vqeTheta;
      }

      const res = await executeResearchAlgorithm(selectedAlgo, params);
      setResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute algorithm");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleExecute();
  }, [selectedAlgo, groverQubits, groverMarked, djOracle, bvSecret, sdBits, qftQubits]);

  return (
    <div className="flex flex-col gap-6">
      {/* Algorithm Selector Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-sm backdrop-blur-md">
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold text-slate-400">Quantum Algorithm:</span>
            <select
              value={selectedAlgo}
              onChange={(e) => setSelectedAlgo(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-mono font-bold text-blue-400"
            >
              <option value="grover">Grover's Search Algorithm (Quadratic Speedup)</option>
              <option value="deutsch_jozsa">Deutsch-Jozsa Algorithm (Exponential Speedup)</option>
              <option value="bernstein_vazirani">Bernstein-Vazirani Algorithm (1-Query Oracle)</option>
              <option value="teleportation">Quantum Teleportation (Entanglement + Feedforward)</option>
              <option value="superdense_coding">Superdense Coding (2 Bits / 1 Qubit)</option>
              <option value="qft">Quantum Fourier Transform (QFT Subroutine)</option>
              <option value="qpe">Quantum Phase Estimation (QPE Subroutine)</option>
              <option value="vqe">Variational Quantum Eigensolver (VQE Demo)</option>
            </select>
          </div>

          {/* Conditional Input Parameters */}
          {selectedAlgo === "grover" && (
            <div className="flex items-center gap-3 font-mono text-xs">
              <div className="flex items-center gap-1.5">
                <span className="text-slate-400">Search Space:</span>
                <select
                  value={groverQubits}
                  onChange={(e) => {
                    const q = parseInt(e.target.value, 10);
                    setGroverQubits(q);
                    setGroverMarked(q === 2 ? "11" : "101");
                  }}
                  className="rounded border border-slate-700 bg-slate-800 px-2 py-1 text-slate-200"
                >
                  <option value={2}>2 Qubits (N = 4)</option>
                  <option value={3}>3 Qubits (N = 8)</option>
                </select>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="text-slate-400">Marked Target |w⟩:</span>
                <input
                  type="text"
                  value={groverMarked}
                  onChange={(e) => setGroverMarked(e.target.value)}
                  className="w-16 rounded border border-slate-700 bg-slate-800 px-2 py-1 font-bold text-emerald-400"
                />
              </div>
            </div>
          )}

          {selectedAlgo === "deutsch_jozsa" && (
            <div className="flex items-center gap-2 font-mono text-xs">
              <span className="text-slate-400">Oracle Property:</span>
              <select
                value={djOracle}
                onChange={(e) => setDjOracle(e.target.value)}
                className="rounded border border-slate-700 bg-slate-800 px-2.5 py-1 text-slate-200"
              >
                <option value="balanced">Balanced (50% 0, 50% 1)</option>
                <option value="constant_zero">Constant f(x) = 0</option>
                <option value="constant_one">Constant f(x) = 1</option>
              </select>
            </div>
          )}

          {selectedAlgo === "bernstein_vazirani" && (
            <div className="flex items-center gap-2 font-mono text-xs">
              <span className="text-slate-400">Hidden Secret s:</span>
              <input
                type="text"
                value={bvSecret}
                onChange={(e) => setBvSecret(e.target.value)}
                className="w-20 rounded border border-slate-700 bg-slate-800 px-2 py-1 font-bold text-purple-400"
              />
            </div>
          )}

          {selectedAlgo === "superdense_coding" && (
            <div className="flex items-center gap-2 font-mono text-xs">
              <span className="text-slate-400">Classical Bits (b₁b₂):</span>
              <select
                value={sdBits}
                onChange={(e) => setSdBits(e.target.value)}
                className="rounded border border-slate-700 bg-slate-800 px-2.5 py-1 text-emerald-400 font-bold"
              >
                <option value="00">00</option>
                <option value="01">01</option>
                <option value="10">10</option>
                <option value="11">11</option>
              </select>
            </div>
          )}

          {selectedAlgo === "qpe" && (
            <div className="flex items-center gap-2 font-mono text-xs">
              <span className="text-slate-400">Eigenphase θ:</span>
              <input
                type="number"
                step="0.125"
                min="0.125"
                max="0.875"
                value={qpePhase}
                onChange={(e) => setQpePhase(parseFloat(e.target.value))}
                className="w-24 rounded border border-slate-700 bg-slate-800 px-2 py-1 text-amber-400 font-bold"
              />
            </div>
          )}
        </div>

        <button
          onClick={handleExecute}
          disabled={loading}
          className="flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 font-display text-xs font-bold transition-all shadow-md cursor-pointer disabled:opacity-50"
        >
          <Play className="h-3.5 w-3.5 fill-current" />
          {loading ? "Executing Qiskit Circuit..." : "Run Algorithm"}
        </button>
      </div>

      {errorMsg && (
        <div className="p-4 rounded-xl border border-rose-800/40 bg-rose-950/20 text-xs font-mono text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Algorithm Output Grid */}
      {result && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column: Problem, Speedup & Outcomes */}
          <div className="flex flex-col gap-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs font-mono text-xs">
            <div>
              <h3 className="font-display text-base font-bold text-slate-100">{result.algorithm}</h3>
              <p className="text-slate-400 mt-1 leading-relaxed text-[11px]">{result.problem}</p>
            </div>

            {result.quantum_speedup && (
              <div className="p-3 rounded-xl border border-blue-500/30 bg-blue-950/20 text-blue-300">
                <span className="font-bold text-[10px] uppercase tracking-wider block text-blue-400 mb-1">
                  Algorithmic Quantum Advantage
                </span>
                <p className="text-[11px] leading-relaxed">{result.quantum_speedup}</p>
              </div>
            )}

            {result.classification_result && (
              <div className="p-3 rounded-xl border border-emerald-500/30 bg-emerald-950/20 text-emerald-300 flex items-center justify-between">
                <span>Oracle Classification:</span>
                <strong className="text-sm">{result.classification_result}</strong>
              </div>
            )}

            {result.recovered_string && (
              <div className="p-3 rounded-xl border border-purple-500/30 bg-purple-950/20 text-purple-300 flex items-center justify-between">
                <span>Recovered Secret s:</span>
                <strong className="text-sm font-bold">{result.recovered_string}</strong>
              </div>
            )}

            {result.energy_expectation !== undefined && (
              <div className="p-3 rounded-xl border border-emerald-500/30 bg-emerald-950/20 text-emerald-300">
                <div className="flex justify-between">
                  <span>Variational Energy ⟨H⟩:</span>
                  <strong className="text-sm">{result.energy_expectation}</strong>
                </div>
                <div className="flex justify-between text-[10px] text-slate-400 mt-1">
                  <span>&lt;Z₀Z₁&gt;: {result.energy_components?.["<Z0 Z1>"]}</span>
                  <span>&lt;X₀&gt;: {result.energy_components?.["<X0>"]}</span>
                </div>
              </div>
            )}

            {/* Measurement Distribution */}
            {result.measurement_results && (
              <div className="p-3 rounded-xl border border-slate-800 bg-slate-950">
                <span className="text-[11px] text-slate-400 block mb-2 font-bold">
                  Sampling Distribution ({result.measurement_results.total_shots} Shots):
                </span>
                <div className="space-y-1.5">
                  {result.measurement_results.distribution?.slice(0, 6).map((d: any) => (
                    <div key={d.bitstring} className="flex items-center justify-between text-[11px]">
                      <span className="font-bold text-slate-200">|{d.bitstring}⟩</span>
                      <div className="w-24 h-1.5 rounded-full bg-slate-800 overflow-hidden mx-2">
                        <div
                          className="h-full bg-emerald-500 rounded-full"
                          style={{ width: `${d.percentage}%` }}
                        />
                      </div>
                      <span className="text-emerald-400 font-semibold">{d.percentage}%</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Right Column (2 cols): Deconstructed Quantum Circuit & ASCII Diagram */}
          <div className="lg:col-span-2 flex flex-col gap-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
            <div className="flex items-center justify-between">
              <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
                <Cpu className="h-4 w-4 text-blue-400" />
                Constructed Quantum Circuit Architecture
              </h4>
              <div className="flex items-center gap-3 text-xs font-mono text-slate-400">
                <span>Depth: <strong className="text-blue-400">{result.circuit?.depth}</strong></span>
                <span>Total Gates: <strong className="text-emerald-400">{result.circuit?.total_gates}</strong></span>
              </div>
            </div>

            <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 font-mono text-xs text-slate-300 overflow-x-auto max-h-96 leading-relaxed">
              {result.circuit?.ascii_diagram || "-- Generating ASCII --"}
            </pre>

            {result.takeaway && (
              <div className="p-3 rounded-xl border border-slate-800 bg-slate-950 text-xs font-mono text-slate-300">
                <span className="text-slate-500 block text-[10px] uppercase font-bold mb-0.5">Scientific Takeaway:</span>
                {result.takeaway}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

