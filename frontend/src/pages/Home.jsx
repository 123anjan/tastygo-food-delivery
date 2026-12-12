import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Search } from "lucide-react";
import { getCategories, getRestaurants } from "../api/menu";
import useFetch from "../hooks/useFetch";
import RestaurantCard from "../components/restaurant/RestaurantCard";
import Button from "../components/ui/Button";
import Spinner from "../components/ui/Spinner";

export default function Home() {
  const navigate = useNavigate();
  const [q, setQ] = useState("");
  const { data: categories } = useFetch(getCategories, []);
  const { data: top, loading } = useFetch(
    () => getRestaurants({ ordering: "-rating" }),
    [],
  );

  const search = (e) => {
    e.preventDefault();
    navigate(`/restaurants?search=${encodeURIComponent(q)}`);
  };

  return (
    <div className="space-y-10">
      <section className="rounded-3xl bg-linear-to-br from-brand-500 to-brand-700 px-6 py-14 text-center text-white">
        <h1 className="text-3xl font-extrabold sm:text-5xl">
          Hungry? Get your favourite food delivered
        </h1>
        <p className="mt-3 text-brand-100">
          Order from the best restaurants near you.
        </p>
        <form
          onSubmit={search}
          className="mx-auto mt-8 flex w-full max-w-3xl items-center gap-2 rounded-2xl bg-white p-2 text-left shadow-2xl ring-4 ring-white/30 focus-within:ring-white/70"
        >
          <Search
            aria-hidden="true"
            size={24}
            className="ml-3 shrink-0 text-brand-600"
          />
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search restaurants or dishes..."
            aria-label="Search restaurants or dishes"
            className="min-w-0 flex-1 bg-transparent px-2 py-4 text-base font-medium text-gray-900 placeholder:text-gray-500 focus:outline-none sm:text-lg"
          />
          <Button className="min-h-12 rounded-xl bg-gray-900 px-6 text-base font-bold shadow-sm hover:bg-black sm:px-8">
            Search
          </Button>
        </form>
      </section>

      {categories?.length > 0 && (
        <section>
          <h2 className="mb-3 text-lg font-bold">Popular categories</h2>
          <div className="flex flex-wrap gap-2">
            {categories.map((c) => (
              <Link
                key={c.id}
                to={`/restaurants?search=${encodeURIComponent(c.name)}`}
                className="rounded-full bg-white px-4 py-2 text-sm font-medium ring-1 ring-gray-200 hover:bg-brand-50 hover:text-brand-600"
              >
                {c.name}
              </Link>
            ))}
          </div>
        </section>
      )}

      <section>
        <div className="mb-3 flex items-end justify-between">
          <h2 className="text-lg font-bold">Top rated restaurants</h2>
          <Link
            to="/restaurants"
            className="text-sm font-semibold text-brand-600"
          >
            See all →
          </Link>
        </div>
        {loading ? (
          <Spinner />
        ) : (
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {top?.results.slice(0, 6).map((r) => (
              <RestaurantCard key={r.id} restaurant={r} />
            ))}
          </div>
        )}
      </section>

      <section className="grid gap-4 text-center sm:grid-cols-3">
        {[
          ["1. Pick", "Choose a restaurant and dishes you love."],
          ["2. Order", "Add to cart, enter your address and pay."],
          ["3. Enjoy", "Track your order until it reaches your door."],
        ].map(([t, d]) => (
          <div
            key={t}
            className="rounded-2xl bg-white p-6 ring-1 ring-gray-100"
          >
            <h3 className="font-bold text-brand-600">{t}</h3>
            <p className="mt-1 text-sm text-gray-500">{d}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
