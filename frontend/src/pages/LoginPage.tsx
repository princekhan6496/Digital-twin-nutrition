import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { login as loginApi } from "../services/endpoints";
import { useAuth } from "../hooks/useAuth";

const schema = z.object({
  email: z.string().email(),
  password: z.string().min(1, "Password is required"),
});
type FormData = z.infer<typeof schema>;

export default function LoginPage() {
  const { register, handleSubmit, formState: { errors } } = useForm<FormData>({ resolver: zodResolver(schema) });
  const [error, setError] = useState("");
  const { login } = useAuth();
  const navigate = useNavigate();

  const onSubmit = async (data: FormData) => {
    setError("");
    try {
      const user = await loginApi(data.email, data.password);
      login(user);
      navigate("/");
    } catch {
      setError("Invalid email or password");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-clinical-50">
      <div className="bg-white p-8 rounded-lg shadow-md w-full max-w-md">
        <h1 className="text-xl font-bold text-clinical-700 mb-1">Digital Twin Nutrition Platform</h1>
        <p className="text-sm text-gray-500 mb-6">Research and decision-support prototype</p>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Email</label>
            <input {...register("email")} className="w-full border rounded px-3 py-2" placeholder="you@example.com" />
            {errors.email && <p className="text-red-600 text-xs mt-1">{errors.email.message}</p>}
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Password</label>
            <input type="password" {...register("password")} className="w-full border rounded px-3 py-2" />
            {errors.password && <p className="text-red-600 text-xs mt-1">{errors.password.message}</p>}
          </div>
          {error && <p className="text-red-600 text-sm">{error}</p>}
          <button type="submit" className="w-full bg-clinical-600 text-white py-2 rounded hover:bg-clinical-700">
            Sign in
          </button>
        </form>
        <p className="text-sm text-gray-500 mt-4">
          No account? <Link to="/register" className="text-clinical-600 font-medium">Register</Link>
        </p>
        <div className="mt-6 text-xs text-gray-400 border-t pt-3">
          Demo: admin@digitaltwin.demo / dr.sharma@digitaltwin.demo / priya.patient@digitaltwin.demo — see README for passwords.
        </div>
      </div>
    </div>
  );
}
