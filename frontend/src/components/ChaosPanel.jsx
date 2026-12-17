const SCENARIOS = [
  { id: "normal", label: "Normal Winter Day", desc: "Fresh nearby sensors, safe AQI" },
  { id: "smog_spike", label: "Smog Spike (AQI 412)", desc: "Triggers CRITICAL escalation + SNS" },
  { id: "station_offline", label: "Primary Station Offline", desc: "Tests stale/distant backup weighting" },
  { id: "cold_wave", label: "Cold Wave (4°C)", desc: "Low temperature safety nudge" },
];

export default function ChaosPanel({ onSimulate, loading, activeMode }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-slate-900 p-5 text-white shadow-sm">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold uppercase tracking-wide text-indigo-300">
            Live Simulation / Chaos Panel
          </h3>
          <p className="text-xs text-slate-400">
            Inject edge cases to test WinterGuard's agent reasoning live.
          </p>
        </div>
        {loading && <span className="text-xs text-amber-300">Evaluating...</span>}
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {SCENARIOS.map((s) => (
          <button
            key={s.id}
            disabled={loading}
            onClick={() => onSimulate(s.id)}
            className={`rounded-xl border p-3 text-left transition ${
              activeMode === s.id
                ? "border-indigo-400 bg-indigo-600/30"
                : "border-slate-700 bg-slate-800 hover:border-slate-500"
            } disabled:opacity-50`}
          >
            <div className="text-sm font-bold">{s.label}</div>
            <div className="mt-1 text-xs text-slate-400">{s.desc}</div>
          </button>
        ))}
      </div>
    </div>
  );
}
