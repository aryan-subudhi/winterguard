import { useEffect, useState } from "react";
import StatusHero from "./components/StatusHero";
import ReasoningLog from "./components/ReasoningLog";
import ChaosPanel from "./components/ChaosPanel";

const API_URL = import.meta.env.VITE_API_URL || "";

export default function App() {
  const [decision, setDecision] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeMode, setActiveMode] = useState("normal");

  const fetchDashboard = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/dashboard?userId=demo`);
      const data = await res.json();
      setDecision(data.latest_decision);
    } catch (err) {
      console.error("Failed to fetch dashboard:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleSimulate = async (mode) => {
    setActiveMode(mode);
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/simulate?userId=demo`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode }),
      });
      const data = await res.json();
      setDecision(data.decision);
    } catch (err) {
      console.error("Simulation failed:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (API_URL) fetchDashboard();
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-8 text-slate-900">
      <div className="mx-auto max-w-5xl space-y-6">
        <header className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h1 className="text-3xl font-extrabold tracking-tight text-slate-900">
              WinterGuard
            </h1>
            <p className="text-sm text-slate-600">
              Agentic winter safety guardian for Papa (Ramesh) · New Delhi
            </p>
          </div>
          <span className="rounded-full bg-indigo-100 px-3 py-1 text-xs font-bold text-indigo-700">
            Powered by AWS Lambda · DynamoDB · Strands Agents · SNS
          </span>
        </header>

        <StatusHero decision={decision} />
        <ChaosPanel
          onSimulate={handleSimulate}
          loading={loading}
          activeMode={activeMode}
        />
        <ReasoningLog decision={decision} />
      </div>
    </div>
  );
}
