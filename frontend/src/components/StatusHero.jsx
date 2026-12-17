export default function StatusHero({ decision }) {
  if (!decision) return null;

  const styles = {
    SAFE: "bg-emerald-50 border-emerald-300 text-emerald-900",
    CAUTION: "bg-amber-50 border-amber-300 text-amber-900",
    CRITICAL: "bg-red-50 border-red-300 text-red-900",
  };

  const badgeStyles = {
    SAFE: "bg-emerald-600 text-white",
    CAUTION: "bg-amber-500 text-white",
    CRITICAL: "bg-red-600 text-white",
  };

  const risk = decision.risk_level || "SAFE";

  return (
    <div className={`rounded-2xl border-2 p-6 shadow-sm ${styles[risk]}`}>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <span className={`inline-block rounded-full px-3 py-1 text-xs font-bold tracking-wide ${badgeStyles[risk]}`}>
            {risk}
          </span>
          <h2 className="mt-2 text-2xl font-bold">{decision.caregiver_summary}</h2>
        </div>

        <div className="text-right">
          <div className="text-xs font-semibold uppercase tracking-wide opacity-75">
            Confidence
          </div>
          <div className="text-3xl font-extrabold">{decision.confidence}%</div>
          <div className="mt-1 h-2 w-32 overflow-hidden rounded-full bg-black/10">
            <div
              className="h-full bg-current transition-all duration-300"
              style={{ width: `${decision.confidence}%` }}
            />
          </div>
        </div>
      </div>

      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <div className="rounded-xl bg-white/75 p-4">
          <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Message to Parent (SNS)
          </div>
          <p className="mt-1 text-sm font-medium text-slate-800">
            "{decision.parent_message}"
          </p>
          <span
            className={`mt-2 inline-block rounded px-2 py-0.5 text-xs font-semibold ${
              decision.should_alert
                ? "bg-red-100 text-red-700"
                : "bg-slate-200 text-slate-700"
            }`}
          >
            {decision.should_alert ? "Alert Sent" : "Suppressed (Cooldown / Safe)"}
          </span>
        </div>

        <div className="rounded-xl bg-white/75 p-4">
          <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Safer Outdoor Window
          </div>
          <p className="mt-1 text-base font-bold text-slate-900">
            {decision.recommended_window}
          </p>
          <p className="mt-1 text-xs text-slate-600">
            Updated: {new Date(decision.timestamp).toLocaleTimeString()}
          </p>
        </div>
      </div>
    </div>
  );
}
