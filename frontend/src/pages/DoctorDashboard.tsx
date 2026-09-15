import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listPatients, getPendingReview, approveDiet, rejectDiet } from "../services/endpoints";
import type { Patient, DietPlan } from "../types";
import Card from "../components/Card";
import { StatusBadge } from "../components/Indicators";

export default function DoctorDashboard() {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [pending, setPending] = useState<DietPlan[]>([]);

  const refresh = () => {
    listPatients().then(setPatients);
    getPendingReview().then(setPending);
  };

  useEffect(() => { refresh(); }, []);

  const handleApprove = async (id: string) => {
    await approveDiet(id, "Approved after review.");
    refresh();
  };

  const handleReject = async (id: string) => {
    await rejectDiet(id, "Rejected — needs revision.");
    refresh();
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Doctor Dashboard</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card title="Patients"><p className="text-3xl font-bold">{patients.length}</p></Card>
        <Card title="Pending Approvals"><p className="text-3xl font-bold">{pending.length}</p></Card>
        <Card title="Quick Links">
          <Link to="/patients" className="text-clinical-600 text-sm font-medium">View all patients →</Link>
        </Card>
      </div>

      <Card title="Diet Plans Pending Review">
        {pending.length === 0 ? (
          <p className="text-sm text-gray-500">No plans awaiting review.</p>
        ) : (
          <div className="divide-y">
            {pending.map((plan) => (
              <div key={plan.id} className="py-3 flex items-center justify-between">
                <div>
                  <StatusBadge status={plan.status} />
                  <span className="ml-2 text-sm">{plan.total_calories} kcal, {plan.total_protein_g}g protein — overall score {plan.overall_score}</span>
                </div>
                <div className="flex gap-2">
                  <Link to={`/patients/${plan.patient_id}`} className="text-xs text-clinical-600 underline">View patient</Link>
                  <button onClick={() => handleApprove(plan.id)} className="bg-emerald-600 text-white text-xs px-3 py-1 rounded hover:bg-emerald-700">Approve</button>
                  <button onClick={() => handleReject(plan.id)} className="bg-red-500 text-white text-xs px-3 py-1 rounded hover:bg-red-600">Reject</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card title="My Patients">
        <div className="divide-y">
          {patients.map((p) => (
            <Link key={p.id} to={`/patients/${p.id}`} className="py-2 flex justify-between text-sm hover:bg-gray-50 px-2 -mx-2 rounded">
              <span>{p.full_name}</span>
              <span className="text-gray-500">{p.email}</span>
            </Link>
          ))}
          {patients.length === 0 && <p className="text-sm text-gray-500">No patients assigned yet.</p>}
        </div>
      </Card>
    </div>
  );
}
