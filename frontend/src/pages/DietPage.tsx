import { useEffect, useState } from "react";
import { useMyPatient } from "../hooks/useMyPatient";
import { getCurrentDiet, getAllDiets } from "../services/endpoints";
import type { DietPlan } from "../types";
import Card from "../components/Card";
import { StatusBadge, ScoreBar } from "../components/Indicators";

const MEALS = ["breakfast", "lunch", "dinner", "snack"];

export default function DietPage() {
  const { patient, loading } = useMyPatient();
  const [plan, setPlan] = useState<DietPlan | null>(null);
  const [history, setHistory] = useState<DietPlan[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!patient) return;
    getCurrentDiet(patient.id).then(setPlan).catch(() => setError("No approved diet plan yet."));
    getAllDiets(patient.id).then(setHistory).catch(() => {});
  }, [patient]);

  if (loading) return <p>Loading...</p>;
  if (!patient) return <p>No patient record found.</p>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Your Diet Plan</h1>

      {plan ? (
        <>
          <div className="flex items-center gap-3">
            <StatusBadge status={plan.status} />
            <span className="text-sm text-gray-500">Generated {new Date(plan.created_at).toLocaleDateString()}</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Card title="Daily Totals">
              <div className="grid grid-cols-2 gap-2 text-sm">
                <div>Calories: <strong>{plan.total_calories}</strong> kcal</div>
                <div>Protein: <strong>{plan.total_protein_g}</strong> g</div>
                <div>Carbs: <strong>{plan.total_carbs_g}</strong> g</div>
                <div>Fat: <strong>{plan.total_fat_g}</strong> g</div>
                <div>Fiber: <strong>{plan.total_fiber_g}</strong> g</div>
                <div>Sodium: <strong>{plan.total_sodium_mg}</strong> mg</div>
              </div>
            </Card>
            <Card title="Optimization Scores">
              <ScoreBar label="Overall Score" value={plan.overall_score} />
              <ScoreBar label="Constraint Compliance" value={plan.constraint_compliance} />
              <ScoreBar label="Preference Fit" value={plan.preference_score} />
              <ScoreBar label="Meal Diversity" value={plan.diversity_score} />
            </Card>
          </div>

          {MEALS.map((meal) => {
            const items = plan.items.filter((i) => i.meal_type === meal);
            if (items.length === 0) return null;
            return (
              <Card key={meal} title={meal}>
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-left text-gray-500 border-b">
                      <th className="py-1">Food</th><th>Servings</th><th>Calories</th><th>Protein</th><th>Carbs</th><th>Fat</th>
                    </tr>
                  </thead>
                  <tbody>
                    {items.map((item) => (
                      <tr key={item.id} className="border-b last:border-0">
                        <td className="py-1">{item.food_name}</td>
                        <td>{item.servings}</td>
                        <td>{item.calories}</td>
                        <td>{item.protein_g}g</td>
                        <td>{item.carbs_g}g</td>
                        <td>{item.fat_g}g</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </Card>
            );
          })}

          {plan.explanations.length > 0 && (
            <Card title="Why these foods were chosen">
              <ul className="list-disc pl-5 text-sm space-y-1 text-gray-700">
                {plan.explanations.map((exp, i) => <li key={i}>{exp}</li>)}
              </ul>
            </Card>
          )}
        </>
      ) : (
        <p className="text-sm text-gray-500">{error}</p>
      )}

      {history.length > 0 && (
        <Card title="Plan History">
          <div className="divide-y text-sm">
            {history.map((h) => (
              <div key={h.id} className="py-2 flex justify-between items-center">
                <span>{new Date(h.created_at).toLocaleDateString()} — {h.total_calories} kcal</span>
                <StatusBadge status={h.status} />
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
}
