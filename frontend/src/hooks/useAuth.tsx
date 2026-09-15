import { createContext, useContext, useState, ReactNode } from "react";
import type { AuthUser, Role } from "../types";

interface AuthContextValue {
  user: AuthUser | null;
  login: (user: AuthUser) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

function loadStoredUser(): AuthUser | null {
  const token = localStorage.getItem("access_token");
  const role = localStorage.getItem("role") as Role | null;
  const user_id = localStorage.getItem("user_id");
  const full_name = localStorage.getItem("full_name");
  if (!token || !role || !user_id || !full_name) return null;
  return { access_token: token, role, user_id, full_name };
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(loadStoredUser());

  const login = (authUser: AuthUser) => {
    localStorage.setItem("access_token", authUser.access_token);
    localStorage.setItem("role", authUser.role);
    localStorage.setItem("user_id", authUser.user_id);
    localStorage.setItem("full_name", authUser.full_name);
    setUser(authUser);
  };

  const logout = () => {
    localStorage.clear();
    setUser(null);
  };

  return <AuthContext.Provider value={{ user, login, logout }}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
}
