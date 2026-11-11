import React from "react";
import { cn } from "../../../lib/utils";

interface BlochSphereViewProps {
  qubitIndex?: number;
  blochVector: {
    x: number;
    y: number;
    z: number;
    length?: number;
  };
  purity?: number;
  classification?: string;
  size?: number;
  showLabels?: boolean;
}

export default function BlochSphereView({
  qubitIndex,
  blochVector,
  purity,
  classification,
  size = 130,
  showLabels = true,
}: BlochSphereViewProps) {
  const cx = size / 2;
  const cy = size / 2;
  const r = (size / 2) - 18;

  // Isometric / orthographic projection for Bloch vector
  const vx = blochVector.x || 0;
  const vy = blochVector.y || 0;
  const vz = blochVector.z || 0;

  const px = cx + r * (vx * 0.866 - vy * 0.3);
  const py = cy - r * (vz * 0.88 + vy * 0.2);

  const length = blochVector.length !== undefined ? blochVector.length : Math.sqrt(vx * vx + vy * vy + vz * vz);

  return (
    <div className="flex flex-col items-center justify-center p-3 rounded-xl border border-slate-800 bg-slate-950/70 shadow-xs">
      {qubitIndex !== undefined && (
        <div className="flex items-center justify-between w-full border-b border-slate-800/80 pb-2 mb-2 font-mono text-xs">
          <span className="font-bold text-blue-400">Qubit q_{qubitIndex}</span>
          {classification && (
            <span
              className={cn(
                "rounded px-1.5 py-0.5 text-[10px] font-bold border",
                classification === "PURE"
                  ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
                  : classification === "MAXIMALLY_MIXED"
                  ? "bg-purple-500/10 border-purple-500/30 text-purple-400"
                  : "bg-amber-500/10 border-amber-500/30 text-amber-400"
              )}
            >
              {classification}
            </span>
          )}
        </div>
      )}

      {/* SVG Sphere */}
      <svg
        width={size}
        height={size}
        viewBox={`0 0 ${size} ${size}`}
        className="overflow-visible select-none my-1"
      >
        <defs>
          <radialGradient id={`bloch-glow-${qubitIndex || 0}`} cx="45%" cy="40%" r="60%">
            <stop offset="0%" stopColor="#1e293b" stopOpacity="0.8" />
            <stop offset="100%" stopColor="#030712" stopOpacity="0.95" />
          </radialGradient>
        </defs>

        {/* Sphere boundary */}
        <circle
          cx={cx}
          cy={cy}
          r={r}
          fill={`url(#bloch-glow-${qubitIndex || 0})`}
          stroke="#334155"
          strokeWidth="1.5"
        />

        {/* Equator projection */}
        <ellipse
          cx={cx}
          cy={cy}
          rx={r}
          ry={r * 0.32}
          fill="none"
          stroke="#475569"
          strokeDasharray="3 3"
          strokeWidth="1"
        />

        {/* Z Axis */}
        <line
          x1={cx}
          y1={cy - r - 4}
          x2={cx}
          y2={cy + r + 4}
          stroke="#64748b"
          strokeWidth="1"
          strokeDasharray="2 2"
        />

        {/* X Axis */}
        <line
          x1={cx - r * 0.75}
          y1={cy + r * 0.25}
          x2={cx + r * 0.75}
          y2={cy - r * 0.25}
          stroke="#475569"
          strokeWidth="1"
        />

        {/* Pole labels */}
        {showLabels && (
          <>
            <text
              x={cx}
              y={cy - r - 6}
              fill="#94a3b8"
              fontSize="10"
              textAnchor="middle"
              fontFamily="monospace"
              fontWeight="bold"
            >
              |0⟩
            </text>
            <text
              x={cx}
              y={cy + r + 13}
              fill="#94a3b8"
              fontSize="10"
              textAnchor="middle"
              fontFamily="monospace"
              fontWeight="bold"
            >
              |1⟩
            </text>
          </>
        )}

        {/* State vector */}
        <line
          x1={cx}
          y1={cy}
          x2={px}
          y2={py}
          stroke={length > 0.85 ? "#38bdf8" : "#f59e0b"}
          strokeWidth="2.5"
          strokeLinecap="round"
        />

        {/* Origin dot */}
        <circle cx={cx} cy={cy} r="2.5" fill="#64748b" />

        {/* State vector tip dot */}
        <circle
          cx={px}
          cy={py}
          r="4"
          fill={length > 0.85 ? "#0284c7" : "#d97706"}
          stroke={length > 0.85 ? "#38bdf8" : "#fbbf24"}
          strokeWidth="1.5"
        />
      </svg>

      {/* Numerical Metrics */}
      <div className="w-full mt-2 space-y-1 font-mono text-[11px] text-slate-300 bg-slate-900/60 rounded-lg p-2 border border-slate-800">
        <div className="flex justify-between">
          <span className="text-slate-500">r⃗ = (x, y, z):</span>
          <span className="text-slate-200">
            ({vx.toFixed(2)}, {vy.toFixed(2)}, {vz.toFixed(2)})
          </span>
        </div>
        <div className="flex justify-between">
          <span className="text-slate-500">Length |r⃗|:</span>
          <strong className={length > 0.85 ? "text-blue-400" : "text-amber-400"}>
            {length.toFixed(4)}
          </strong>
        </div>
        {purity !== undefined && (
          <div className="flex justify-between">
            <span className="text-slate-500">Purity Tr(ρ²):</span>
            <strong className={purity > 0.95 ? "text-emerald-400" : "text-purple-400"}>
              {purity.toFixed(4)}
            </strong>
          </div>
        )}
      </div>
    </div>
  );
}

