import { useState } from "react";
import toast from "react-hot-toast";
import { createAddress } from "../../api/orders";
import { getErrorMessage } from "../../utils/errors";
import Button from "../ui/Button";

const EMPTY = {
  label: "Home",
  full_name: "",
  phone: "",
  line1: "",
  city: "",
  pincode: "",
};
const inputClass =
  "w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none";

export default function AddressForm({ onSaved, onCancel }) {
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const saved = await createAddress(form);
      toast.success("Address saved");
      onSaved(saved);
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <form
      onSubmit={submit}
      className="mt-3 grid gap-3 rounded-xl bg-gray-50 p-4 sm:grid-cols-2"
    >
      <select className={inputClass} value={form.label} onChange={set("label")}>
        <option>Home</option>
        <option>Work</option>
        <option>Other</option>
      </select>
      <input
        className={inputClass}
        placeholder="Full name"
        required
        value={form.full_name}
        onChange={set("full_name")}
      />
      <input
        className={inputClass}
        placeholder="Phone"
        required
        value={form.phone}
        onChange={set("phone")}
      />
      <input
        className={inputClass}
        placeholder="Pincode"
        required
        value={form.pincode}
        onChange={set("pincode")}
      />
      <input
        className={`${inputClass} sm:col-span-2`}
        placeholder="Address (house, street, area)"
        required
        value={form.line1}
        onChange={set("line1")}
      />
      <input
        className={inputClass}
        placeholder="City"
        required
        value={form.city}
        onChange={set("city")}
      />
      <div className="flex gap-2 sm:col-span-2">
        <Button type="submit" disabled={saving}>
          {saving ? "Saving..." : "Save address"}
        </Button>
        <Button type="button" variant="ghost" onClick={onCancel}>
          Cancel
        </Button>
      </div>
    </form>
  );
}
