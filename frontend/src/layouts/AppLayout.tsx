import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

const NAV_BY_ROLE: Record<string, { to: string; label: string }[]> = {
  patient: [
    { to: "/", label: "Dashboard" },
    { to: "/digital-twin", label: "Digital Twin" },
    { to: "/diet", label: "Diet Plan" },
    { to: "/food-log", label: "Food Log" },
    { to: "/nutrition", label: "Nutrition DB" },
    { to: "/progress", label: "Progress" },
    { to: "/prediction", label: "Prediction" },
    { to: "/simulation", label: "What-If" },
  ],
  doctor: [
    { to: "/", label: "Dashboard" },
    { to: "/patients", label: "Patients" },
  ],
  admin: [
    { to: "/", label: "Admin Dashboard" },
  ],
};

export default function AppLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const links = user ? NAV_BY_ROLE[user.role] || [] : [];

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-clinical-700 text-white px-6 py-3 flex items-center justify-between shadow">
        <div className="font-semibold text-lg">Digital Twin Nutrition Platform</div>
        <nav className="flex gap-4 text-sm">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) => `hover:text-clinical-100 ${isActive ? "font-bold underline" : ""}`}
            >
              {link.label}
            </NavLink>
          ))}
        </nav>
        <div className="flex items-center gap-3 text-sm">
          <span>{user?.full_name} ({user?.role})</span>
          <button
            onClick={() => {
              logout();
              navigate("/login");
            }}
            className="bg-clinical-600 px-3 py-1 rounded hover:bg-clinical-500"
          >
            Logout
          </button>
        </div>
      </header>
      <main className="flex-1 p-6 max-w-7xl mx-auto w-full">
        <Outlet />
      </main>
      <footer className="text-xs text-gray-500 text-center py-3 border-t bg-white">
        This system is a research and decision-support prototype. Diet plans are generated within doctor-defined
        constraints and are not a substitute for professional medical advice.
      </footer>
    </div>
  );
}
