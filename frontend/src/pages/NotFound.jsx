import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <div className="py-24 text-center">
      <h1 className="text-5xl font-extrabold text-brand-600">404</h1>
      <p className="mt-2 text-gray-500">This page doesn't exist.</p>
      <Link to="/" className="mt-5 inline-block font-semibold text-brand-600">
        Go home →
      </Link>
    </div>
  );
}
