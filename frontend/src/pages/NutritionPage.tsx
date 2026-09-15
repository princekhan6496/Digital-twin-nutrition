import { useEffect, useState } from "react";
import { searchFoods } from "../services/endpoints";
import type { Food } from "../types";
import Card from "../components/Card";

export default function NutritionPage() {
  const [foods, setFoods] = useState<Food[]>([]);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");

  useEffect(() => {
    searchFoods(query || undefined, category || undefined).then(setFoods);
  }, [query, category]);

  const categories = Array.from(new Set(foods.map((f) => f.category))).sort();

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-gray-800">Nutrition Knowledge Base</h1>
      <p className="text-sm text-gray-500">
        All entries are clearly labeled by source. Demo entries are synthetic placeholder data for software
        validation, not verified clinical nutrition data.
      </p>
      <div className="flex gap-3">
        <input placeholder="Search foods..." value={query} onChange={(e) => setQuery(e.target.value)} className="flex-1 border rounded px-3 py-2 text-sm" />
        <select value={category} onChange={(e) => setCategory(e.target.value)} className="border rounded px-3 py-2 text-sm">
          <option value="">All categories</option>
          {categories.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </div>
      <Card>
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-gray-500 border-b">
              <th className="py-1">Food</th><th>Category</th><th>Serving (g)</th><th>Cal</th><th>Protein</th><th>Carbs</th><th>Fat</th><th>Fiber</th><th>Sodium</th><th>Source</th>
            </tr>
          </thead>
          <tbody>
            {foods.map((f) => (
              <tr key={f.id} className="border-b last:border-0">
                <td className="py-1">{f.food_name}<div className="text-xs text-gray-400">{f.regional_name}</div></td>
                <td>{f.category}</td>
                <td>{f.serving_size_g}</td>
                <td>{f.calories}</td>
                <td>{f.protein_g}g</td>
                <td>{f.carbs_g}g</td>
                <td>{f.fat_g}g</td>
                <td>{f.fiber_g}g</td>
                <td>{f.sodium_mg}mg</td>
                <td className="text-xs">{f.source}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {foods.length === 0 && <p className="text-sm text-gray-500 py-4">No foods match your search.</p>}
      </Card>
    </div>
  );
}
