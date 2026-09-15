import { useState } from "react";
import { useMyPatient } from "../hooks/useMyPatient";
import { runSimulation } from "../services/endpoints";
import type { SimulationRun } from "../types";
import Card from "../components/Card";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from "recharts";

export default function SimulationPage() {
  const { patient, loading } = useMyPatient();
  const [scenarioName, setScenarioName] = useState("Higher activity");
  const [calorieDelta, setCalorieDelta] = useState(0);
  const [activityDelta, setActivityDelta] = useState(20);
  const [adherence, setAdherence] = useState(85);
  const [horizon, setHorizon] = useState(30);
  const [result, setResult] = useState<SimulationRun | null>(null);
  const [busy, setBusy] = useState(false);

  const run = async () => {
    if (!patient) return;
    setBusy(true);
    const res = await runSimulation({
      patient_id: patient.id, scenario_name: scenarioName, calorie_delta_pct: calorieDelta,
      activity_delta_pct: activityDelta, adherence_target_pct: adherence, horizon_days: horizon,
    });
    setResult(res);
    setBusy(false);
  };

  if (loading) return <p>Loading...</p>;
  if (!patient) return <p>No patient record found.</p>;

  const chartData = result
    ? result.baseline_trajectory.map((point, i) => ({
        day: point.day, baseline: point.predicted_weight_kg, scenario: result.scenario_trajectory[i]?.predicted_weight_kg,
      }))
    : [];

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">What-If Simulation</h1>
      <p className="text-sm text-gray-500">
        Compare your current trajectory against a hypothetical scenario. These are model-based estimates, not guarantees.
      </p>

      <Card title="Scenario Controls">
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          <div>
            <label className="block text-xs font-medium mb-1">Scenario name</label>
            <input value={scenarioName} onChange={(e) => setScenarioName(e.target.value)} className="w-full border rounded px-2 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Calorie change (%)</label>
            <input type="number" value={calorieDelta} onChange={(e) => setCalorieDelta(parseFloat(e.target.value))} className="w-full border rounded px-2 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Activity change (%)</label>
            <input type="number" value={activityDelta} onChange={(e) => setActivityDelta(parseFloat(e.target.value))} className="w-full border rounded px-2 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Assumed adherence (%)</label>
            <input type="number" value={adherence} onChange={(e) => setAdherence(parseFloat(e.target.value))} className="w-full border rounded px-2 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Horizon (days)</label>
            <input type="number" value={horizon} onChange={(e) => setHorizon(parseInt(e.target.value, 10))} className="w-full border rounded px-2 py-2 text-sm" />
          </div>
        </div>
        <button onClick={run} disabled={busy} className="mt-4 bg-clinical-600 text-white px-4 py-2 rounded text-sm hover:bg-clinical-700 disabled:opacity-50">
          {busy ? "Running..." : "Run Simulation"}
        </button>
      </Card>

      {result && (
        <>
          <Card title={`Baseline vs "${result.scenario_name}"`}>
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="day" label={{ value: "Days", position: "insideBottom", offset: -5 }} />
                <YAxis domain={["auto", "auto"]} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="baseline" stroke="#94a3b8" strokeWidth={2} name="Current trajectory" />
                <Line type="monotone" dataKey="scenario" stroke="#0f8a6b" strokeWidth={2} name={result.scenario_name} />
              </LineChart>
            </ResponsiveContainer>
          </Card>
          <Card title="Summary">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div>Baseline final weight: <strong>{result.summary.baseline_final_weight_kg} kg</strong></div>
              <div>Scenario final weight: <strong>{result.summary.scenario_final_weight_kg} kg</strong></div>
              <div>Difference: <strong>{result.summary.weight_difference_kg} kg</strong></div>
              <div>Assumed adherence: <strong>{result.summary.assumed_adherence_pct}%</strong></div>
            </div>
            <p className="text-xs text-gray-500 mt-3 italic">{result.summary.disclaimer as string}</p>
          </Card>
        </>
      )}
    </div>
  );
}
