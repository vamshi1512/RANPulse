import { createContext, type PropsWithChildren, useContext, useEffect, useState } from "react";

import { api, ApiError } from "@/lib/api";
import type { AuthSession } from "@/types/api";

const STORAGE_KEY = "ranpulse-session";

interface AuthContextValue {
  session: AuthSession | null;
  hydrated: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  clearError: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: PropsWithChildren) {
  const [session, setSession] = useState<AuthSession | null>(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (!stored) {
      return null;
    }
    try {
      return JSON.parse(stored) as AuthSession;
    } catch {
      localStorage.removeItem(STORAGE_KEY);
      return null;
    }
  });
  const [hydrated, setHydrated] = useState(() => !session);
  const [error, setError] = useState<string | null>(null);
  const token = session?.access_token;

  useEffect(() => {
    if (!token) {
      return;
    }
    api
      .me(token)
      .then((user) => {
        setSession((current) => {
          if (!current) {
            return null;
          }
          const next = { ...current, user };
          localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
          return next;
        });
      })
      .catch(() => {
        setSession(null);
        localStorage.removeItem(STORAGE_KEY);
      })
      .finally(() => setHydrated(true));
  }, [token]);

  async function login(email: string, password: string) {
    try {
      setError(null);
      const next = await api.login(email, password);
      setSession(next);
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    } catch (error) {
      const message =
        error instanceof ApiError ? error.message : "Unable to reach the RANPulse API. Check backend availability.";
      setError(message);
      throw error;
    }
  }

  function logout() {
    setSession(null);
    setError(null);
    localStorage.removeItem(STORAGE_KEY);
  }

  return (
    <AuthContext.Provider
      value={{
        session,
        hydrated,
        error,
        login,
        logout,
        clearError: () => setError(null),
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return context;
}
