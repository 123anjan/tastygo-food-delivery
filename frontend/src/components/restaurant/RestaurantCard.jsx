import { Link } from "react-router-dom";
import { Clock, Star } from "lucide-react";
import { formatINR } from "../../utils/format";
import FoodImage from "../menu/FoodImage";

export default function RestaurantCard({ restaurant: r }) {
  return (
    <Link
      to={`/restaurants/${r.slug}`}
      className="group block overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-gray-100 transition hover:shadow-md"
    >
      <div className="relative aspect-3/2 overflow-hidden bg-gray-100">
        <FoodImage
          imageUrl={r.image_url}
          fallbackUrl={r.local_image_url}
          alt={r.name}
          loading="lazy"
          className={`h-full w-full object-cover transition group-hover:scale-105 ${r.is_open ? "" : "grayscale"}`}
        />
        {!r.is_open && (
          <span className="absolute left-3 top-3 rounded bg-gray-900/80 px-2 py-1 text-xs font-semibold text-white">
            Closed
          </span>
        )}
      </div>
      <div className="p-4">
        <div className="flex items-start justify-between gap-2">
          <h3 className="font-semibold">{r.name}</h3>
          <span className="inline-flex items-center gap-1 rounded bg-green-600 px-1.5 py-0.5 text-xs font-bold text-white">
            <Star size={12} fill="currentColor" /> {r.rating}
          </span>
        </div>
        <p className="mt-1 text-sm text-gray-500">{r.cuisine}</p>
        <div className="mt-3 flex items-center gap-4 text-xs text-gray-500">
          <span className="inline-flex items-center gap-1">
            <Clock size={14} /> {r.delivery_time_min} min
          </span>
          <span>Delivery {formatINR(r.delivery_fee)}</span>
        </div>
      </div>
    </Link>
  );
}
