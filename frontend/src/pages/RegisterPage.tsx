import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { register as registerApi } from "../services/endpoints";
import { useAuth } from "../hooks/useAuth";

const schema = z.object({
  full_name: z.string().min(2, "Full name is required"),
  email: z.string().email(),
  password: z.string().min(8, "At least 8 characters"),
  sex: z.enum(["male", "female", "unspecified"]).optional(),
  height_cm: z.coerce.number().min(100).max(250).optional(),
});
type FormData = z.infer<typeof schema>;

export default function RegisterPage() {
  const { register, handleSubmit, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema), defaultValues: { sex: "unspecified", height_cm: 170 },
  });
  const [error, setError] = useState("");
  const { login } = useAuth();
  const navigate = useNavigate();

  const onSubmit = async (data: FormData) => {
    setError("");
    try {
      const user = await registerApi(data);
      login(user);
      navigate("/");
    } catch (err: unknown) {
      const message = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setError(message || "Registration failed");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-clinical-50 py-10">
      <div className="bg-white p-8 rounded-lg shadow-md w-full max-w-md">
        <h1 className="text-xl font-bold text-clinical-700 mb-1">Create Patient Account</h1>
        <p className="text-sm text-gray-500 mb-6">
          Doctor accounts are created by a system administrator; ask your clinic to set one up for you.
        </p>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Full name</label>
            <input {...register("full_name")} className="w-full border rounded px-3 py-2" />
            {errors.full_name && <p className="text-red-600 text-xs mt-1">{errors.full_name.message}</p>}
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Email</label>
            <input {...register("email")} className="w-full border rounded px-3 py-2" />
            {errors.email && <p className="text-red-600 text-xs mt-1">{errors.email.message}</p>}
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Password</label>
            <input type="password" {...register("password")} className="w-full border rounded px-3 py-2" />
            {errors.password && <p className="text-red-600 text-xs mt-1">{errors.password.message}</p>}
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium mb-1">Sex</label>
              <select {...register("sex")} className="w-full border rounded px-3 py-2">
                <option value="unspecified">Unspecified</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Height (cm)</label>
              <input type="number" {...register("height_cm")} className="w-full border rounded px-3 py-2" />
            </div>
          </div>
          {error && <p className="text-red-600 text-sm">{error}</p>}
          <button type="submit" className="w-full bg-clinical-600 text-white py-2 rounded hover:bg-clinical-700">
            Create account
          </button>
        </form>
        <p className="text-sm text-gray-500 mt-4">
          Already registered? <Link to="/login" className="text-clinical-600 font-medium">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
