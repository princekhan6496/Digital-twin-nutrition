import { useEffect, useState } from "react";
import { useMyPatient } from "../hooks/useMyPatient";
import { getDigitalTwin, getDigitalTwinHistory, refreshDigitalTwin } from "../services/endpoints";
import type { DigitalTwinState } from "../types";
import Card from "../components/Card";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from "recharts";

export default function DigitalTwinPage() {
  const { patient, loading } = useMyPatient();
  const [current, setCurrent] = useState<DigitalTwinState | null>(null);
  const [history, setHistory] = useState<DigitalTwinState[]>([]);
  const [refreshing, setRefreshing] = useState(false);

  const load = (patientId: string) => {
    getDigitalTwin(patientId).then(setCurrent);
    getDigitalTwinHistory(patientId).then(setHistory);
  };

  useEffect(() => {
    if (patient) load(patient.id);
  }, [patient]);

  const handleRefresh = async () => {
    if (!patient) return;
    setRefreshing(true);
    await refreshDigitalTwin(patient.id);
    load(patient.id);
    setRefreshing(false);
  };

  if (loading) return <p>Loading...</p>;
  if (!patient) return <p>No patient record found.</p>;

  const chartData = history.slice().reverse().map((h) => ({
    date: h.created_at.slice(0, 10), weight: h.weight_kg, adherence: h.adherence_score_7d,
  }));

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-800">Digital Twin</h1>
        <button onClick={handleRefresh} disabled={refreshing} className="bg-clinical-600 text-white px-4 py-2 rounded text-sm hover:bg-clinical-700">
          {refreshing ? "Refreshing..." : "Refresh state"}
        </button>
      </div>

      {current && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Card title="Weight"><p className="text-2xl font-bold">{current.weight_kg} kg</p></Card>
          <Card title="BMR"><p className="text-2xl font-bold">{current.bmr_kcal} kcal</p></Card>
          <Card title="TDEE"><p className="text-2xl font-bold">{current.tdee_kcal} kcal</p></Card>
          <Card title="Adherence"><p className="text-2xl font-bold">{current.adherence_score_7d}%</p></Card>
        </div>
      )}

      <Card title="Weight and Adherence Timeline">
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" domain={[0, 100]} />
              <Tooltip />
              <Legend />
              <Line yAxisId="left" type="monotone" dataKey="weight" stroke="#0f8a6b" name="Weight (kg)" />
              <Line yAxisId="right" type="monotone" dataKey="adherence" stroke="#f59e0b" name="Adherence (%)" />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <p className="text-sm text-gray-500">No twin history yet.</p>
        )}
      </Card>

      <Card title="Recent State Changes">
        <div className="divide-y">
          {history.slice(0, 10).map((h) => (
            <div key={h.id} className="py-2 text-sm flex justify-between">
              <span>{h.change_reason}</span>
              <span className="text-gray-500">{new Date(h.created_at).toLocaleString()}</span>
            </div>
          ))}
          {history.length === 0 && <p className="text-sm text-gray-500">No state history available.</p>}
        </div>
      </Card>
    </div>
  );
}
