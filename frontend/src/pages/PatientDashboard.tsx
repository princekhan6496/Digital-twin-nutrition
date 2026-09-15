import { useEffect, useState } from "react";
import { useMyPatient } from "../hooks/useMyPatient";
import { getDigitalTwin, getCurrentDiet, listRecommendations, predictionHistory } from "../services/endpoints";
import type { DigitalTwinState, DietPlan, DoctorRecommendation, Prediction } from "../types";
import Card from "../components/Card";
import { StatusBadge } from "../components/Indicators";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";

export default function PatientDashboard() {
  const { patient, loading } = useMyPatient();
  const [twin, setTwin] = useState<DigitalTwinState | null>(null);
  const [diet, setDiet] = useState<DietPlan | null>(null);
  const [recommendation, setRecommendation] = useState<DoctorRecommendation | null>(null);
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [dietError, setDietError] = useState("");

  useEffect(() => {
    if (!patient) return;
    getDigitalTwin(patient.id).then(setTwin).catch(() => {});
    getCurrentDiet(patient.id).then(setDiet).catch(() => setDietError("No approved diet plan yet. Your doctor needs to generate and approve one."));
    listRecommendations(patient.id).then((recs) => setRecommendation(recs[0] || null)).catch(() => {});
    predictionHistory(patient.id).then(setPredictions).catch(() => {});
  }, [patient]);

  if (loading) return <p>Loading...</p>;
  if (!patient) return <p>No patient record found for this account.</p>;

  const trajectory = predictions.slice().reverse().map((p) => ({ name: p.created_at.slice(0, 10), weight: p.predicted_weight_kg }));

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Welcome, {patient.full_name}</h1>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card title="Current Weight">
          <p className="text-3xl font-bold">{twin?.weight_kg ?? "-"} kg</p>
        </Card>
        <Card title="BMI">
          <p className="text-3xl font-bold">{twin?.bmi ?? "-"}</p>
        </Card>
        <Card title="7-Day Adherence">
          <p className="text-3xl font-bold">{twin?.adherence_score_7d ?? 0}%</p>
        </Card>
        <Card title="Digital Twin Status">
          <p className="text-sm text-gray-600">{twin?.change_reason || "Not yet initialized"}</p>
        </Card>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card title="Current Diet Plan">
          {diet ? (
            <div>
              <StatusBadge status={diet.status} />
              <div className="grid grid-cols-2 gap-2 mt-3 text-sm">
                <div>Calories: <strong>{diet.total_calories}</strong> kcal</div>
                <div>Protein: <strong>{diet.total_protein_g}</strong> g</div>
                <div>Carbs: <strong>{diet.total_carbs_g}</strong> g</div>
                <div>Fat: <strong>{diet.total_fat_g}</strong> g</div>
              </div>
            </div>
          ) : (
            <p className="text-sm text-gray-500">{dietError}</p>
          )}
        </Card>

        <Card title="Latest Doctor Recommendation">
          {recommendation ? (
            <div className="text-sm space-y-1">
              <p>Calorie target: <strong>{recommendation.calorie_target}</strong> kcal</p>
              <p>Protein min: <strong>{recommendation.protein_min_g}</strong> g</p>
              <p>Sodium max: <strong>{recommendation.sodium_max_mg}</strong> mg</p>
              <p>Pattern: <strong>{recommendation.dietary_pattern}</strong></p>
              {recommendation.notes && <p className="text-gray-500 italic">"{recommendation.notes}"</p>}
            </div>
          ) : (
            <p className="text-sm text-gray-500">No recommendation issued yet.</p>
          )}
        </Card>
      </div>

      <Card title="Predicted Weight Trajectory">
        {trajectory.length > 0 ? (
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={trajectory}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis domain={["auto", "auto"]} />
              <Tooltip />
              <Line type="monotone" dataKey="weight" stroke="#0f8a6b" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <p className="text-sm text-gray-500">No predictions yet. Visit the Prediction page to generate one.</p>
        )}
      </Card>
    </div>
  );
}
