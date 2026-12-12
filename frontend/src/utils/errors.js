const flat = (v) =>
  typeof v === "string"
    ? v
    : Array.isArray(v)
      ? v.map(flat).join(" ")
      : Object.values(v ?? {})
          .map(flat)
          .join(" ");

export function getErrorMessage(err) {
  const d = err?.response?.data;
  if (!d) return "Network error. Is the server running?";
  if (d.detail) return d.detail;
  return flat(d);
}
