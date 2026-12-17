export default function ReasoningLog({ decision }) {
  if (!decision) return null;

  return (
    <div className="grid gap-6 md:grid-cols-2">
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 className="text-sm font-bold uppercase tracking-wide text-slate-500">
          Agent Reasoning Steps
        </h3>
        <ul className="mt-3 space-y-2">
          {(decision.reasoning_steps || []).map((step, i) => (
            <li key={i} className="flex items-start gap-2 text-sm text-slate-700">
              <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-indigo-500" />
              <span>{step}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 className="text-sm font-bold uppercase tracking-wide text-slate-500">
          Sensor Feeds Evaluated
        </h3>
        <div className="mt-3 space-y-2">
          {(decision.readings || []).map((r, i) => (
            <div
              key={i}
              className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 px-3 py-2 text-sm"
            >
              <div>
                <div className="font-semibold text-slate-800">{r.source_station}</div>
                <div className="text-xs text-slate-500">
                  {r.distance_km} km away · {r.staleness_mins}m old
                </div>
              </div>
              <div className="text-right">
                {r.status === "offline" ? (
                  <span className="rounded bg-red-100 px-2 py-0.5 text-xs font-bold text-red-700">
                    OFFLINE
                  </span>
                ) : (
                  <span className="font-mono text-xs font-bold text-slate-800">
                    AQI {r.aqi} · {r.temp_c}°C
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
