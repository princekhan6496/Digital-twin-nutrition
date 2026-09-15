export type Role = "patient" | "doctor" | "admin";

export interface AuthUser {
  access_token: string;
  role: Role;
  user_id: string;
  full_name: string;
}

export interface PatientProfile {
  dietary_pattern: string;
  allergies: string[];
  food_restrictions: string[];
  liked_food_ids: string[];
  disliked_food_ids: string[];
  activity_level: string;
}

export interface Patient {
  id: string;
  user_id: string;
  doctor_id: string | null;
  full_name: string;
  email: string;
  date_of_birth: string | null;
  sex: string;
  height_cm: number;
  profile: PatientProfile | null;
}

export interface DoctorRecommendation {
  id: string;
  patient_id: string;
  doctor_id: string;
  calorie_target: number;
  protein_min_g: number;
  carb_min_g: number;
  carb_max_g: number;
  fat_min_g: number;
  fat_max_g: number;
  fiber_min_g: number;
  sodium_max_mg: number;
  sugar_max_g: number;
  dietary_pattern: string;
  allergies: string[];
  food_restrictions: string[];
  avoid_sugary_drinks: boolean;
  notes: string;
  is_active: boolean;
  created_at: string;
}

export interface DigitalTwinState {
  id: string;
  patient_id: string;
  weight_kg: number;
  bmi: number;
  bmr_kcal: number;
  tdee_kcal: number;
  avg_daily_calories_7d: number;
  avg_daily_protein_7d: number;
  avg_activity_minutes_7d: number;
  adherence_score_7d: number;
  nutritional_targets: Record<string, number>;
  predicted_state: Record<string, number>;
  actual_observation: Record<string, number>;
  change_reason: string;
  is_current: boolean;
  created_at: string;
}

export interface Food {
  id: string;
  food_name: string;
  regional_name: string;
  category: string;
  serving_size_g: number;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  fiber_g: number;
  sugar_g: number;
  sodium_mg: number;
  vegetarian: boolean;
  vegan: boolean;
  allergens: string[];
  cost_per_serving: number;
  source: string;
  meal_type: string;
}

export interface DietPlanItem {
  id: string;
  food_id: string;
  food_name: string;
  meal_type: string;
  servings: number;
  day_number: number;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
}

export interface DietPlan {
  id: string;
  patient_id: string;
  recommendation_id: string;
  status: "PENDING_REVIEW" | "APPROVED" | "MODIFIED" | "REJECTED";
  nutrition_score: number;
  constraint_compliance: number;
  preference_score: number;
  diversity_score: number;
  cost_score: number;
  overall_score: number;
  total_calories: number;
  total_protein_g: number;
  total_carbs_g: number;
  total_fat_g: number;
  total_fiber_g: number;
  total_sodium_mg: number;
  explanations: string[];
  doctor_note: string;
  created_at: string;
  items: DietPlanItem[];
}

export interface Prediction {
  id: string;
  patient_id: string;
  horizon_days: number;
  predicted_weight_kg: number;
  lower_bound_kg: number;
  upper_bound_kg: number;
  model_version: string;
  created_at: string;
}

export interface SimulationRun {
  id: string;
  patient_id: string;
  scenario_name: string;
  scenario_params: Record<string, number>;
  baseline_trajectory: { day: number; predicted_weight_kg: number }[];
  scenario_trajectory: { day: number; predicted_weight_kg: number }[];
  summary: Record<string, number | string | boolean>;
}

export interface PatientAnalytics {
  weight_trend: { date: string; weight_kg: number }[];
  activity_trend: { date: string; minutes: number }[];
  adherence_trend: { date: string; adherence: number }[];
  plan_scores: { date: string; status: string; overall_score: number }[];
  predicted_vs_actual: { created_at: string; predicted: number; actual: number; error: number }[];
  total_plans: number;
  approved_plans: number;
}
