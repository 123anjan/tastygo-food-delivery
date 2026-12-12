import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../utils/errors";
import Button from "../components/ui/Button";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    first_name: "",
    email: "",
    phone: "",
    password: "",
  });
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      await register(form);
      toast.success("Account created!");
      navigate("/", { replace: true });
    } catch (err) {
      toast.error(getErrorMessage(err));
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
      <h1 className="text-2xl font-extrabold">Create account</h1>
      <input
        className={input}
        required
        placeholder="Your name"
        value={form.first_name}
        onChange={set("first_name")}
      />
      <input
        className={input}
        type="email"
        required
        placeholder="Email"
        value={form.email}
        onChange={set("email")}
      />
      <input
        className={input}
        placeholder="Phone"
        value={form.phone}
        onChange={set("phone")}
      />
      <input
        className={input}
        type="password"
        required
        minLength={8}
        placeholder="Password (min 8 characters)"
        value={form.password}
        onChange={set("password")}
      />
      <Button className="w-full py-3" disabled={busy}>
        {busy ? "Creating..." : "Register"}
      </Button>
      <p className="text-center text-sm text-gray-500">
        Already registered?{" "}
        <Link to="/login" className="font-semibold text-brand-600">
          Login
        </Link>
      </p>
    </form>
  );
}
