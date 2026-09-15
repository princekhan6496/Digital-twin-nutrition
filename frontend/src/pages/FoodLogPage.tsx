import { useEffect, useState } from "react";
import { useMyPatient } from "../hooks/useMyPatient";
import { searchFoods, logFood, logWeight, logActivity, getFoodLogs, getWeightLogs } from "../services/endpoints";
import type { Food } from "../types";
import Card from "../components/Card";

const today = () => new Date().toISOString().slice(0, 10);

export default function FoodLogPage() {
  const { patient, loading } = useMyPatient();
  const [foods, setFoods] = useState<Food[]>([]);
  const [query, setQuery] = useState("");
  const [selectedFood, setSelectedFood] = useState("");
  const [mealType, setMealType] = useState("breakfast");
  const [servings, setServings] = useState(1);
  const [weight, setWeight] = useState("");
  const [activityMinutes, setActivityMinutes] = useState("");
  const [message, setMessage] = useState("");
  const [foodLogs, setFoodLogs] = useState<{ id: string; log_date: string; meal_type: string; servings: number; food_name: string; calories: number }[]>([]);
  const [weightLogs, setWeightLogs] = useState<{ log_date: string; weight_kg: number }[]>([]);

  useEffect(() => {
    searchFoods(query || undefined).then(setFoods);
  }, [query]);

  const refresh = () => {
    if (!patient) return;
    getFoodLogs(patient.id).then(setFoodLogs);
    getWeightLogs(patient.id).then(setWeightLogs);
  };

  useEffect(() => { refresh(); }, [patient]);

  const submitFood = async () => {
    if (!patient || !selectedFood) return;
    await logFood(patient.id, selectedFood, today(), mealType, servings);
    setMessage("Food logged successfully");
    refresh();
  };

  const submitWeight = async () => {
    if (!patient || !weight) return;
    await logWeight(patient.id, today(), parseFloat(weight));
    setMessage("Weight logged successfully — digital twin updated");
    setWeight("");
    refresh();
  };

  const submitActivity = async () => {
    if (!patient || !activityMinutes) return;
    await logActivity(patient.id, today(), parseInt(activityMinutes, 10));
    setMessage("Activity logged successfully — digital twin updated");
    setActivityMinutes("");
  };

  if (loading) return <p>Loading...</p>;
  if (!patient) return <p>No patient record found.</p>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Daily Logs</h1>
      {message && <div className="bg-clinical-50 text-clinical-700 px-4 py-2 rounded text-sm">{message}</div>}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card title="Log a meal">
          <input placeholder="Search foods..." value={query} onChange={(e) => setQuery(e.target.value)} className="w-full border rounded px-3 py-2 mb-2 text-sm" />
          <select value={selectedFood} onChange={(e) => setSelectedFood(e.target.value)} className="w-full border rounded px-3 py-2 mb-2 text-sm">
            <option value="">Select food</option>
            {foods.map((f) => <option key={f.id} value={f.id}>{f.food_name} ({f.calories} kcal)</option>)}
          </select>
          <div className="flex gap-2 mb-2">
            <select value={mealType} onChange={(e) => setMealType(e.target.value)} className="flex-1 border rounded px-2 py-2 text-sm">
              {["breakfast", "lunch", "dinner", "snack"].map((m) => <option key={m} value={m}>{m}</option>)}
            </select>
            <input type="number" step="0.5" min="0.5" value={servings} onChange={(e) => setServings(parseFloat(e.target.value))} className="w-20 border rounded px-2 py-2 text-sm" />
          </div>
          <button onClick={submitFood} disabled={!selectedFood} className="w-full bg-clinical-600 text-white py-2 rounded text-sm hover:bg-clinical-700 disabled:opacity-50">
            Log Food
          </button>
        </Card>

        <Card title="Log weight">
          <input type="number" step="0.1" placeholder="Weight (kg)" value={weight} onChange={(e) => setWeight(e.target.value)} className="w-full border rounded px-3 py-2 mb-2 text-sm" />
          <button onClick={submitWeight} disabled={!weight} className="w-full bg-clinical-600 text-white py-2 rounded text-sm hover:bg-clinical-700 disabled:opacity-50">
            Log Weight
          </button>
        </Card>

        <Card title="Log activity">
          <input type="number" placeholder="Minutes active" value={activityMinutes} onChange={(e) => setActivityMinutes(e.target.value)} className="w-full border rounded px-3 py-2 mb-2 text-sm" />
          <button onClick={submitActivity} disabled={!activityMinutes} className="w-full bg-clinical-600 text-white py-2 rounded text-sm hover:bg-clinical-700 disabled:opacity-50">
            Log Activity
          </button>
        </Card>
      </div>

      <Card title="Recent Food Logs (30 days)">
        <table className="w-full text-sm">
          <thead><tr className="text-left text-gray-500 border-b"><th>Date</th><th>Meal</th><th>Food</th><th>Servings</th><th>Calories</th></tr></thead>
          <tbody>
            {foodLogs.map((l) => (
              <tr key={l.id} className="border-b last:border-0">
                <td className="py-1">{l.log_date}</td><td>{l.meal_type}</td><td>{l.food_name}</td><td>{l.servings}</td><td>{l.calories}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {foodLogs.length === 0 && <p className="text-sm text-gray-500">No logs yet.</p>}
      </Card>

      <Card title="Recent Weight Logs">
        <div className="flex flex-wrap gap-3 text-sm">
          {weightLogs.slice(-10).map((w, i) => (
            <span key={i} className="bg-gray-100 px-3 py-1 rounded">{w.log_date}: {w.weight_kg} kg</span>
          ))}
        </div>
      </Card>
    </div>
  );
}
