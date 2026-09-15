import { useEffect, useState } from "react";
import { listPatients } from "../services/endpoints";
import type { Patient } from "../types";
import { useAuth } from "./useAuth";

export function useMyPatient() {
  const { user } = useAuth();
  const [patient, setPatient] = useState<Patient | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!user || user.role !== "patient") {
      setLoading(false);
      return;
    }
    listPatients()
      .then((patients) => setPatient(patients[0] || null))
      .catch(() => setError("Could not load patient record"))
      .finally(() => setLoading(false));
  }, [user]);

  return { patient, loading, error };
}
