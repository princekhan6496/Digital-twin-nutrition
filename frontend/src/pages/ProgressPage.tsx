import { useEffect, useState } from "react";
import { useMyPatient } from "../hooks/useMyPatient";
import { getAnalytics } from "../services/endpoints";
import type { PatientAnalytics } from "../types";
import Card from "../components/Card";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, BarChart, Bar } from "recharts";

export default function ProgressPage() {
  const { patient, loading } = useMyPatient();
  const [analytics, setAnalytics] = useState<PatientAnalytics | null>(null);

  useEffect(() => {
    if (patient) getAnalytics(patient.id).then(setAnalytics);
  }, [patient]);

  if (loading) return <p>Loading...</p>;
  if (!patient) return <p>No patient record found.</p>;
  if (!analytics) return <p>Loading analytics...</p>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Progress</h1>

      <Card title="Weight Trend">
        {analytics.weight_trend.length > 0 ? (
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={analytics.weight_trend}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" hide />
              <YAxis domain={["auto", "auto"]} />
              <Tooltip />
              <Line type="monotone" dataKey="weight_kg" stroke="#0f8a6b" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        ) : <p className="text-sm text-gray-500">No weight logs yet.</p>}
      </Card>

      <Card title="Activity Trend (minutes/day)">
        {analytics.activity_trend.length > 0 ? (
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={analytics.activity_trend}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" hide />
              <YAxis />
              <Tooltip />
              <Bar dataKey="minutes" fill="#0c6f56" />
            </BarChart>
          </ResponsiveContainer>
        ) : <p className="text-sm text-gray-500">No activity logs yet.</p>}
      </Card>

      <Card title="Adherence Over Time">
        {analytics.adherence_trend.length > 0 ? (
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={analytics.adherence_trend}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" hide />
              <YAxis domain={[0, 100]} />
              <Tooltip />
              <Line type="monotone" dataKey="adherence" stroke="#f59e0b" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        ) : <p className="text-sm text-gray-500">No adherence data yet.</p>}
      </Card>

      {analytics.predicted_vs_actual.length > 0 && (
        <Card title="Predicted vs Actual Weight">
          <table className="w-full text-sm">
            <thead><tr className="text-left text-gray-500 border-b"><th>Date</th><th>Predicted</th><th>Actual</th><th>Error</th></tr></thead>
            <tbody>
              {analytics.predicted_vs_actual.map((p, i) => (
                <tr key={i} className="border-b last:border-0">
                  <td className="py-1">{p.created_at.slice(0, 10)}</td><td>{p.predicted} kg</td><td>{p.actual} kg</td><td>{p.error} kg</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </div>
  );
}
