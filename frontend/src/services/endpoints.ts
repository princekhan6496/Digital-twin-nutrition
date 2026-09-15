import api from "./api";
import type {
  AuthUser, Patient, DoctorRecommendation, DigitalTwinState, Food, DietPlan,
  Prediction, SimulationRun, PatientAnalytics,
} from "../types";

export async function login(email: string, password: string): Promise<AuthUser> {
  const { data } = await api.post("/api/auth/login", { email, password });
  return data;
}

export async function register(payload: Record<string, unknown>): Promise<AuthUser> {
  const { data } = await api.post("/api/auth/register", payload);
  return data;
}

export async function createDoctor(payload: Record<string, unknown>): Promise<AuthUser> {
  const { data } = await api.post("/api/auth/doctors", payload);
  return data;
}

export async function listPatients(): Promise<Patient[]> {
  const { data } = await api.get("/api/patients");
  return data;
}

export async function getPatient(patientId: string): Promise<Patient> {
  const { data } = await api.get(`/api/patients/${patientId}`);
  return data;
}

export async function updateProfile(patientId: string, payload: Record<string, unknown>): Promise<Patient> {
  const { data } = await api.put(`/api/patients/${patientId}/profile`, payload);
  return data;
}

export async function createPatient(email: string, full_name: string, password: string): Promise<Patient> {
  const { data } = await api.post(`/api/patients`, null, { params: { email, full_name, password } });
  return data;
}

export async function createRecommendation(payload: Record<string, unknown>): Promise<DoctorRecommendation> {
  const { data } = await api.post("/api/doctor-recommendations", payload);
  return data;
}

export async function listRecommendations(patientId: string): Promise<DoctorRecommendation[]> {
  const { data } = await api.get(`/api/doctor-recommendations/patient/${patientId}`);
  return data;
}

export async function getDigitalTwin(patientId: string): Promise<DigitalTwinState> {
  const { data } = await api.get(`/api/patients/${patientId}/digital-twin`);
  return data;
}

export async function getDigitalTwinHistory(patientId: string): Promise<DigitalTwinState[]> {
  const { data } = await api.get(`/api/patients/${patientId}/digital-twin/history`);
  return data;
}

export async function refreshDigitalTwin(patientId: string): Promise<DigitalTwinState> {
  const { data } = await api.post(`/api/patients/${patientId}/digital-twin/refresh`);
  return data;
}

export async function generateDiet(patientId: string, days = 1): Promise<DietPlan> {
  const { data } = await api.post("/api/diet/generate", { patient_id: patientId, days });
  return data;
}

export async function getCurrentDiet(patientId: string): Promise<DietPlan> {
  const { data } = await api.get(`/api/diet/${patientId}/current`);
  return data;
}

export async function getAllDiets(patientId: string): Promise<DietPlan[]> {
  const { data } = await api.get(`/api/diet/${patientId}/all`);
  return data;
}

export async function getPendingReview(): Promise<DietPlan[]> {
  const { data } = await api.get("/api/diet/pending/review");
  return data;
}

export async function approveDiet(planId: string, doctor_note = ""): Promise<DietPlan> {
  const { data } = await api.post(`/api/diet/${planId}/approve`, { doctor_note });
  return data;
}

export async function rejectDiet(planId: string, doctor_note = ""): Promise<DietPlan> {
  const { data } = await api.post(`/api/diet/${planId}/reject`, { doctor_note });
  return data;
}

export async function modifyDiet(planId: string, doctor_note: string, item_ids_to_remove: string[]): Promise<DietPlan> {
  const { data } = await api.post(`/api/diet/${planId}/modify`, { doctor_note, item_ids_to_remove });
  return data;
}

export async function searchFoods(q?: string, category?: string): Promise<Food[]> {
  const { data } = await api.get("/api/foods/search", { params: { q, category } });
  return data;
}

export async function logFood(patient_id: string, food_id: string, log_date: string, meal_type: string, servings: number) {
  const { data } = await api.post("/api/food-log", { patient_id, food_id, log_date, meal_type, servings });
  return data;
}

export async function logWeight(patient_id: string, log_date: string, weight_kg: number) {
  const { data } = await api.post("/api/weight-log", { patient_id, log_date, weight_kg });
  return data;
}

export async function logActivity(patient_id: string, log_date: string, activity_minutes: number, activity_type = "general") {
  const { data } = await api.post("/api/activity-log", { patient_id, log_date, activity_minutes, activity_type });
  return data;
}

export async function getWeightLogs(patientId: string) {
  const { data } = await api.get(`/api/weight-log/${patientId}`);
  return data as { log_date: string; weight_kg: number }[];
}

export async function getFoodLogs(patientId: string) {
  const { data } = await api.get(`/api/food-log/${patientId}`);
  return data as { id: string; log_date: string; meal_type: string; servings: number; food_name: string; calories: number }[];
}

export async function predictWeight(patient_id: string, horizon_days = 30): Promise<Prediction> {
  const { data } = await api.post("/api/predictions/weight", { patient_id, horizon_days });
  return data;
}

export async function predictionHistory(patientId: string): Promise<Prediction[]> {
  const { data } = await api.get(`/api/predictions/${patientId}/history`);
  return data;
}

export async function runSimulation(payload: Record<string, unknown>): Promise<SimulationRun> {
  const { data } = await api.post("/api/simulations", payload);
  return data;
}

export async function listSimulations(patientId: string): Promise<SimulationRun[]> {
  const { data } = await api.get(`/api/simulations/patient/${patientId}`);
  return data;
}

export async function getAnalytics(patientId: string): Promise<PatientAnalytics> {
  const { data } = await api.get(`/api/analytics/${patientId}`);
  return data;
}

export async function getEvaluation(patientId: string) {
  const { data } = await api.get(`/api/analytics/${patientId}/evaluation`);
  return data;
}

export async function adminUsers() {
  const { data } = await api.get("/api/admin/users");
  return data;
}

export async function adminAuditLogs() {
  const { data } = await api.get("/api/admin/audit-logs");
  return data;
}

export async function adminModelVersions() {
  const { data } = await api.get("/api/admin/model-versions");
  return data;
}

export async function adminSystemAnalytics() {
  const { data } = await api.get("/api/admin/system-analytics");
  return data;
}
