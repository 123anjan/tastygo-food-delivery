import { createContext, useContext, useEffect, useState } from "react";
import * as authApi from "../api/auth";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  // Only "loading" at the start if we have a saved token to check
  const [loading, setLoading] = useState(() => Boolean(localStorage.getItem("access")));

  // On page load: if we have a token, find out who the user is
  useEffect(() => {
    if (!localStorage.getItem("access")) return;
    authApi
      .getMe()
      .then(setUser)
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, []);

  const login = async (email, password) => {
    const tokens = await authApi.login(email, password);
    localStorage.setItem("access", tokens.access);
    localStorage.setItem("refresh", tokens.refresh);
    setUser(await authApi.getMe());
  };

  const register = async (form) => {
    await authApi.register(form);
    await login(form.email, form.password);
  };

  const logout = () => {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}