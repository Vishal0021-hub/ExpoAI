import React, { createContext, useContext, useEffect, useState } from "react";
import { expoApi } from "../services/api";

export interface UserProfile {
  id: number;
  email: string;
  full_name: string;
  role: string;
  organization: string;
}

interface AuthContextType {
  user: UserProfile | null;
  token: string | null;
  login: (email: string, pass: string) => Promise<void>;
  register: (email: string, pass: string, fullName: string, role?: string, organization?: string) => Promise<void>;
  logout: () => void;
  loginAsDemo: (type: "lead" | "exec") => Promise<void>;
}

const AuthContext = createContext<AuthContextType | null>(null);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(() => {
    const saved = localStorage.getItem("expoai_user");
    return saved ? JSON.parse(saved) : {
      id: 1,
      email: "lead.analyst@expoai.in",
      full_name: "Captain Rajesh Sharma",
      role: "Lead Chartering Analyst",
      organization: "Paradip Bulk Terminal Operations",
    };
  });
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("expoai_token"));

  useEffect(() => {
    if (user) {
      localStorage.setItem("expoai_user", JSON.stringify(user));
    } else {
      localStorage.removeItem("expoai_user");
    }
  }, [user]);

  const login = async (email: string, pass: string) => {
    const res = await expoApi.login(email, pass);
    setUser(res.user);
    setToken(res.access_token);
    localStorage.setItem("expoai_token", res.access_token);
  };

  const register = async (
    email: string,
    pass: string,
    fullName: string,
    role?: string,
    organization?: string
  ) => {
    const res = await expoApi.register(email, pass, fullName, role, organization);
    setUser(res.user);
    setToken(res.access_token);
    localStorage.setItem("expoai_token", res.access_token);
  };

  const loginAsDemo = async (type: "lead" | "exec") => {
    const email = type === "lead" ? "lead.analyst@expoai.in" : "procurement.exec@expoai.in";
    await login(email, "expoai123!");
  };

  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem("expoai_token");
    localStorage.removeItem("expoai_user");
  };

  return (
    <AuthContext.Provider value={{ user, token, login, register, logout, loginAsDemo }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
};
