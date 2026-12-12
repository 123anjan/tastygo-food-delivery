import { Minus, Plus } from "lucide-react";

export default function QuantityStepper({ value, onChange }) {
  return (
    <div className="inline-flex items-center rounded-lg border border-brand-600 text-brand-600">
      <button
        className="p-1.5"
        aria-label="Decrease"
        onClick={() => onChange(value - 1)}
      >
        <Minus size={16} />
      </button>
      <span className="w-7 text-center text-sm font-bold">{value}</span>
      <button
        className="p-1.5"
        aria-label="Increase"
        onClick={() => onChange(value + 1)}
      >
        <Plus size={16} />
      </button>
    </div>
  );
}
