import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import {
  getPatient, getDigitalTwin, listRecommendations, createRecommendation,
  generateDiet, getAllDiets, approveDiet, rejectDiet, getEvaluation,
} from "../services/endpoints";
import type { Patient, DigitalTwinState, DoctorRecommendation, DietPlan } from "../types";
import Card from "../components/Card";
import { StatusBadge, ScoreBar } from "../components/Indicators";

export default function PatientDetailPage() {
  const { patientId } = useParams<{ patientId: string }>();
  const [patient, setPatient] = useState<Patient | null>(null);
  const [twin, setTwin] = useState<DigitalTwinState | null>(null);
  const [recommendations, setRecommendations] = useState<DoctorRecommendation[]>([]);
  const [plans, setPlans] = useState<DietPlan[]>([]);
  const [message, setMessage] = useState("");
  const [evaluation, setEvaluation] = useState<Record<string, Record<string, number | boolean | string>> | null>(null);

  const [calorieTarget, setCalorieTarget] = useState(2000);
  const [proteinMin, setProteinMin] = useState(70);
  const [sodiumMax, setSodiumMax] = useState(2000);
  const [fiberMin, setFiberMin] = useState(25);
  const [pattern, setPattern] = useState("omnivore");
  const [notes, setNotes] = useState("");

  const refresh = () => {
    if (!patientId) return;
    getPatient(patientId).then(setPatient);
    getDigitalTwin(patientId).then(setTwin).catch(() => setTwin(null));
    listRecommendations(patientId).then(setRecommendations);
    getAllDiets(patientId).then(setPlans);
  };

  useEffect(() => { refresh(); }, [patientId]);

  const submitRecommendation = async () => {
    if (!patientId) return;
    await createRecommendation({
      patient_id: patientId, calorie_target: calorieTarget, protein_min_g: proteinMin,
      sodium_max_mg: sodiumMax, fiber_min_g: fiberMin, dietary_pattern: pattern, notes,
    });
    setMessage("Recommendation created — digital twin updated");
    refresh();
  };

  const handleGenerate = async () => {
    if (!patientId) return;
    try {
      await generateDiet(patientId, 1);
      setMessage("Diet plan generated via constraint optimization");
      refresh();
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setMessage(detail || "Diet generation failed");
    }
  };

  const handleApprove = async (id: string) => { await approveDiet(id, "Approved."); refresh(); };
  const handleReject = async (id: string) => { await rejectDiet(id, "Rejected."); refresh(); };
  const handleEvaluate = async () => {
    if (!patientId) return;
    setEvaluation(await getEvaluation(patientId));
  };

  if (!patient) return <p>Loading...</p>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">{patient.full_name}</h1>
      {message && <div className="bg-clinical-50 text-clinical-700 px-4 py-2 rounded text-sm">{message}</div>}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card title="Digital Twin Snapshot">
          {twin ? (
            <div className="grid grid-cols-2 gap-2 text-sm">
              <div>Weight: <strong>{twin.weight_kg} kg</strong></div>
              <div>BMI: <strong>{twin.bmi}</strong></div>
              <div>TDEE: <strong>{twin.tdee_kcal} kcal</strong></div>
              <div>Adherence: <strong>{twin.adherence_score_7d}%</strong></div>
            </div>
          ) : <p className="text-sm text-gray-500">No digital twin state yet.</p>}
        </Card>

        <Card title="Patient Info">
          <div className="text-sm space-y-1">
            <p>Email: {patient.email}</p>
            <p>Sex: {patient.sex}, Height: {patient.height_cm} cm</p>
            <p>Dietary pattern: {patient.profile?.dietary_pattern}</p>
            <p>Allergies: {patient.profile?.allergies.join(", ") || "None"}</p>
          </div>
        </Card>
      </div>

      <Card title="Issue Doctor Recommendation">
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
          <div>
            <label className="block text-xs mb-1">Calorie target</label>
            <input type="number" value={calorieTarget} onChange={(e) => setCalorieTarget(parseFloat(e.target.value))} className="border rounded px-2 py-2 text-sm w-full" />
          </div>
          <div>
            <label className="block text-xs mb-1">Protein min (g)</label>
            <input type="number" value={proteinMin} onChange={(e) => setProteinMin(parseFloat(e.target.value))} className="border rounded px-2 py-2 text-sm w-full" />
          </div>
          <div>
            <label className="block text-xs mb-1">Sodium max (mg)</label>
            <input type="number" value={sodiumMax} onChange={(e) => setSodiumMax(parseFloat(e.target.value))} className="border rounded px-2 py-2 text-sm w-full" />
          </div>
          <div>
            <label className="block text-xs mb-1">Fiber min (g)</label>
            <input type="number" value={fiberMin} onChange={(e) => setFiberMin(parseFloat(e.target.value))} className="border rounded px-2 py-2 text-sm w-full" />
          </div>
          <div>
            <label className="block text-xs mb-1">Dietary pattern</label>
            <select value={pattern} onChange={(e) => setPattern(e.target.value)} className="border rounded px-2 py-2 text-sm w-full">
              <option value="omnivore">Omnivore</option>
              <option value="vegetarian">Vegetarian</option>
              <option value="vegan">Vegan</option>
            </select>
          </div>
        </div>
        <textarea placeholder="Clinical notes" value={notes} onChange={(e) => setNotes(e.target.value)} className="border rounded px-3 py-2 text-sm w-full mt-3" rows={2} />
        <button onClick={submitRecommendation} className="mt-3 bg-clinical-600 text-white px-4 py-2 rounded text-sm hover:bg-clinical-700">
          Save Recommendation
        </button>
      </Card>

      <Card title="Diet Plan Workflow">
        <button onClick={handleGenerate} className="bg-clinical-600 text-white px-4 py-2 rounded text-sm hover:bg-clinical-700 mb-4">
          Generate New Diet Plan (OR-Tools Optimization)
        </button>
        <div className="divide-y">
          {plans.map((plan) => (
            <div key={plan.id} className="py-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <StatusBadge status={plan.status} />
                  <span className="text-sm">{plan.total_calories} kcal, {plan.total_protein_g}g protein</span>
                </div>
                {plan.status === "PENDING_REVIEW" && (
                  <div className="flex gap-2">
                    <button onClick={() => handleApprove(plan.id)} className="bg-emerald-600 text-white text-xs px-3 py-1 rounded hover:bg-emerald-700">Approve</button>
                    <button onClick={() => handleReject(plan.id)} className="bg-red-500 text-white text-xs px-3 py-1 rounded hover:bg-red-600">Reject</button>
                  </div>
                )}
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-2">
                <ScoreBar label="Overall" value={plan.overall_score} />
                <ScoreBar label="Compliance" value={plan.constraint_compliance} />
                <ScoreBar label="Preference" value={plan.preference_score} />
                <ScoreBar label="Diversity" value={plan.diversity_score} />
              </div>
            </div>
          ))}
          {plans.length === 0 && <p className="text-sm text-gray-500">No diet plans generated yet.</p>}
        </div>
      </Card>

      <Card title="Evaluation: Optimization vs Baselines">
        <button onClick={handleEvaluate} className="bg-clinical-600 text-white px-4 py-2 rounded text-sm hover:bg-clinical-700 mb-4">
          Run Evaluation
        </button>
        {evaluation && (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500 border-b">
                <th className="py-1">Strategy</th><th>Calorie Dev %</th><th>Protein Adeq %</th><th>Sodium OK</th><th>Diversity %</th><th>Compliance</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(evaluation).map(([name, metrics]) => (
                <tr key={name} className="border-b last:border-0">
                  <td className="py-1">{name.replace(/_/g, " ")}</td>
                  <td>{metrics.feasible === false ? "infeasible" : `${metrics.calorie_deviation_pct}%`}</td>
                  <td>{metrics.feasible === false ? "-" : `${metrics.protein_adequacy_pct}%`}</td>
                  <td>{metrics.feasible === false ? "-" : String(metrics.sodium_compliant)}</td>
                  <td>{metrics.feasible === false ? "-" : `${metrics.meal_diversity_pct}%`}</td>
                  <td>{metrics.feasible === false ? "-" : metrics.constraint_compliance_score}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  );
}
