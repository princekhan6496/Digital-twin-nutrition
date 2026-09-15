import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import ProtectedRoute from "./components/ProtectedRoute";
import AppLayout from "./layouts/AppLayout";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import PatientDashboard from "./pages/PatientDashboard";
import DoctorDashboard from "./pages/DoctorDashboard";
import AdminDashboard from "./pages/AdminDashboard";
import DigitalTwinPage from "./pages/DigitalTwinPage";
import DietPage from "./pages/DietPage";
import FoodLogPage from "./pages/FoodLogPage";
import NutritionPage from "./pages/NutritionPage";
import ProgressPage from "./pages/ProgressPage";
import PredictionPage from "./pages/PredictionPage";
import SimulationPage from "./pages/SimulationPage";
import PatientsListPage from "./pages/PatientsListPage";
import PatientDetailPage from "./pages/PatientDetailPage";

function HomeRoute() {
  const { user } = useAuth();
  if (user?.role === "doctor") return <DoctorDashboard />;
  if (user?.role === "admin") return <AdminDashboard />;
  return <PatientDashboard />;
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
            <Route path="/" element={<HomeRoute />} />
            <Route path="/digital-twin" element={<ProtectedRoute roles={["patient"]}><DigitalTwinPage /></ProtectedRoute>} />
            <Route path="/diet" element={<ProtectedRoute roles={["patient"]}><DietPage /></ProtectedRoute>} />
            <Route path="/food-log" element={<ProtectedRoute roles={["patient"]}><FoodLogPage /></ProtectedRoute>} />
            <Route path="/nutrition" element={<NutritionPage />} />
            <Route path="/progress" element={<ProtectedRoute roles={["patient"]}><ProgressPage /></ProtectedRoute>} />
            <Route path="/prediction" element={<ProtectedRoute roles={["patient"]}><PredictionPage /></ProtectedRoute>} />
            <Route path="/simulation" element={<ProtectedRoute roles={["patient"]}><SimulationPage /></ProtectedRoute>} />
            <Route path="/patients" element={<ProtectedRoute roles={["doctor", "admin"]}><PatientsListPage /></ProtectedRoute>} />
            <Route path="/patients/:patientId" element={<ProtectedRoute roles={["doctor", "admin"]}><PatientDetailPage /></ProtectedRoute>} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
