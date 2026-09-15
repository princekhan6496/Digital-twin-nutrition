import { useEffect, useState } from "react";
import { adminUsers, adminAuditLogs, adminModelVersions, adminSystemAnalytics, createDoctor } from "../services/endpoints";
import Card from "../components/Card";

interface UserRow { id: string; email: string; full_name: string; role: string; is_active: boolean }
interface AuditRow { id: string; action: string; entity_type: string; entity_id: string; created_at: string }
interface ModelRow { id: string; name: string; version: string; algorithm: string; mae: number; rmse: number; r2: number; is_active: boolean }
interface SystemStats { total_users: number; total_patients: number; total_doctors: number; total_diet_plans: number; approved_diet_plans: number; pending_diet_plans: number }

export default function AdminDashboard() {
  const [users, setUsers] = useState<UserRow[]>([]);
  const [audit, setAudit] = useState<AuditRow[]>([]);
  const [models, setModels] = useState<ModelRow[]>([]);
  const [stats, setStats] = useState<SystemStats | null>(null);
  const [doctorEmail, setDoctorEmail] = useState("");
  const [doctorName, setDoctorName] = useState("");
  const [doctorPassword, setDoctorPassword] = useState("");
  const [doctorMessage, setDoctorMessage] = useState("");

  const refresh = () => {
    adminUsers().then(setUsers);
    adminAuditLogs().then(setAudit);
    adminModelVersions().then(setModels);
    adminSystemAnalytics().then(setStats);
  };

  useEffect(() => { refresh(); }, []);

  const handleCreateDoctor = async () => {
    try {
      await createDoctor({ email: doctorEmail, full_name: doctorName, password: doctorPassword });
      setDoctorMessage(`Doctor account created for ${doctorName}`);
      setDoctorEmail(""); setDoctorName(""); setDoctorPassword("");
      refresh();
    } catch {
      setDoctorMessage("Failed to create doctor — email may already be in use");
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Admin Dashboard</h1>

      <Card title="Create a doctor account">
        <p className="text-xs text-gray-500 mb-3">
          Doctor accounts can only be created by an administrator — there is no public doctor self-registration.
        </p>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <input placeholder="Full name" value={doctorName} onChange={(e) => setDoctorName(e.target.value)} className="border rounded px-3 py-2 text-sm" />
          <input placeholder="Email" value={doctorEmail} onChange={(e) => setDoctorEmail(e.target.value)} className="border rounded px-3 py-2 text-sm" />
          <input placeholder="Temporary password" value={doctorPassword} onChange={(e) => setDoctorPassword(e.target.value)} className="border rounded px-3 py-2 text-sm" />
          <button onClick={handleCreateDoctor} className="bg-clinical-600 text-white rounded px-3 py-2 text-sm hover:bg-clinical-700">Create Doctor</button>
        </div>
        {doctorMessage && <p className="text-sm text-gray-600 mt-2">{doctorMessage}</p>}
      </Card>

      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-6 gap-3">
          <Card title="Users"><p className="text-xl font-bold">{stats.total_users}</p></Card>
          <Card title="Patients"><p className="text-xl font-bold">{stats.total_patients}</p></Card>
          <Card title="Doctors"><p className="text-xl font-bold">{stats.total_doctors}</p></Card>
          <Card title="Diet Plans"><p className="text-xl font-bold">{stats.total_diet_plans}</p></Card>
          <Card title="Approved"><p className="text-xl font-bold">{stats.approved_diet_plans}</p></Card>
          <Card title="Pending"><p className="text-xl font-bold">{stats.pending_diet_plans}</p></Card>
        </div>
      )}

      <Card title="Model Versions">
        <table className="w-full text-sm">
          <thead><tr className="text-left text-gray-500 border-b"><th>Name</th><th>Version</th><th>Algorithm</th><th>MAE</th><th>RMSE</th><th>R2</th><th>Active</th></tr></thead>
          <tbody>
            {models.map((m) => (
              <tr key={m.id} className="border-b last:border-0">
                <td className="py-1">{m.name}</td><td>{m.version}</td><td>{m.algorithm}</td><td>{m.mae}</td><td>{m.rmse}</td><td>{m.r2}</td><td>{m.is_active ? "Yes" : "No"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <Card title="Users">
        <table className="w-full text-sm">
          <thead><tr className="text-left text-gray-500 border-b"><th>Name</th><th>Email</th><th>Role</th><th>Active</th></tr></thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="border-b last:border-0">
                <td className="py-1">{u.full_name}</td><td>{u.email}</td><td>{u.role}</td><td>{u.is_active ? "Yes" : "No"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <Card title="Recent Audit Logs">
        <table className="w-full text-sm">
          <thead><tr className="text-left text-gray-500 border-b"><th>Action</th><th>Entity</th><th>ID</th><th>When</th></tr></thead>
          <tbody>
            {audit.slice(0, 30).map((a) => (
              <tr key={a.id} className="border-b last:border-0">
                <td className="py-1">{a.action}</td><td>{a.entity_type}</td><td className="text-xs">{a.entity_id}</td><td>{new Date(a.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
}
