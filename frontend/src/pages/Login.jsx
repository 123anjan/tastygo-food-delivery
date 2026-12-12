import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../utils/errors";
import Button from "../components/ui/Button";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [form, setForm] = useState({ email: "", password: "" });
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      await login(form.email, form.password);
      toast.success("Welcome back!");
      navigate(location.state?.from?.pathname ?? "/", { replace: true });
    } catch (err) {
      toast.error(
        err.response?.status === 401
          ? "Wrong email or password"
          : getErrorMessage(err),
      );
    } finally {
      setBusy(false);
    }
  };

  const input = "w-full rounded-lg border border-gray-300 px-3 py-2";
  return (
    <form
      onSubmit={submit}
      className="mx-auto max-w-md space-y-4 rounded-2xl bg-white p-8 ring-1 ring-gray-100"
    >
      <h1 className="text-2xl font-extrabold">Login</h1>
      <input
        className={input}
        type="email"
        required
        placeholder="Email"
        value={form.email}
        onChange={(e) => setForm({ ...form, email: e.target.value })}
      />
      <input
        className={input}
        type="password"
        required
        placeholder="Password"
        value={form.password}
        onChange={(e) => setForm({ ...form, password: e.target.value })}
      />
      <Button className="w-full py-3" disabled={busy}>
        {busy ? "Signing in..." : "Login"}
      </Button>
      <p className="text-center text-sm text-gray-500">
        New here?{" "}
        <Link to="/register" className="font-semibold text-brand-600">
          Create an account
        </Link>
      </p>
    </form>
  );
}
