export default function VegBadge({ isVeg }) {
  const color = isVeg
    ? "border-green-600 text-green-600"
    : "border-red-600 text-red-600";
  return (
    <span
      className={`inline-flex h-4 w-4 items-center justify-center rounded-sm border-2 ${color}`}
      title={isVeg ? "Vegetarian" : "Non-vegetarian"}
    >
      <span className="h-2 w-2 rounded-full bg-current" />
    </span>
  );
}
