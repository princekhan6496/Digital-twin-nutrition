import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listPatients, createPatient } from "../services/endpoints";
import type { Patient } from "../types";
import Card from "../components/Card";

export default function PatientsListPage() {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");

  const refresh = () => listPatients().then(setPatients);
  useEffect(() => { refresh(); }, []);

  const handleCreate = async () => {
    try {
      await createPatient(email, fullName, password);
      setMessage(`Patient ${fullName} created successfully`);
      setEmail(""); setFullName(""); setPassword("");
      refresh();
    } catch {
      setMessage("Failed to create patient — email may already be in use");
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Patients</h1>

      <Card title="Register a new patient">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <input placeholder="Full name" value={fullName} onChange={(e) => setFullName(e.target.value)} className="border rounded px-3 py-2 text-sm" />
          <input placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} className="border rounded px-3 py-2 text-sm" />
          <input placeholder="Temporary password" value={password} onChange={(e) => setPassword(e.target.value)} className="border rounded px-3 py-2 text-sm" />
          <button onClick={handleCreate} className="bg-clinical-600 text-white rounded px-3 py-2 text-sm hover:bg-clinical-700">Create Patient</button>
        </div>
        {message && <p className="text-sm text-gray-600 mt-2">{message}</p>}
      </Card>

      <Card title="All Patients">
        <div className="divide-y">
          {patients.map((p) => (
            <Link key={p.id} to={`/patients/${p.id}`} className="py-3 flex justify-between text-sm hover:bg-gray-50 px-2 -mx-2 rounded">
              <span className="font-medium">{p.full_name}</span>
              <span className="text-gray-500">{p.email}</span>
              <span className="text-gray-400">{p.profile?.dietary_pattern}</span>
            </Link>
          ))}
          {patients.length === 0 && <p className="text-sm text-gray-500">No patients yet.</p>}
        </div>
      </Card>
    </div>
  );
}
