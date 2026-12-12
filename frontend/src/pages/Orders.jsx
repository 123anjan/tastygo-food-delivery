import { Link } from "react-router-dom";
import { getOrders } from "../api/orders";
import useFetch from "../hooks/useFetch";
import { formatDate, formatINR } from "../utils/format";
import Spinner from "../components/ui/Spinner";

export default function Orders() {
  const { data, loading } = useFetch(getOrders, []);
  if (loading) return <Spinner />;
  if (!data.results.length)
    return (
      <p className="py-16 text-center text-gray-500">
        No orders yet.{" "}
        <Link className="text-brand-600" to="/restaurants">
          Order now
        </Link>
      </p>
    );

  return (
    <div className="space-y-3">
      <h1 className="text-xl font-bold">My orders</h1>
      {data.results.map((o) => (
        <Link
          key={o.id}
          to={`/orders/${o.id}`}
          className="flex items-center justify-between rounded-2xl bg-white p-4 ring-1 ring-gray-100 hover:shadow-md"
        >
          <div>
            <p className="font-semibold">
              #{o.id} · {o.restaurant_name}
            </p>
            <p className="text-sm text-gray-500">
              {formatDate(o.created_at)} · {o.items.length} item(s)
            </p>
          </div>
          <div className="text-right">
            <p className="font-semibold">{formatINR(o.total)}</p>
            <p className="text-sm font-medium text-brand-600">
              {o.status_label}
            </p>
          </div>
        </Link>
      ))}
    </div>
  );
}
