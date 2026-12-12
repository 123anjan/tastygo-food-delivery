import { useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  Clock,
  MapPin,
  Search,
  ShoppingBag,
  Star,
  X,
} from "lucide-react";
import { getRestaurant } from "../api/menu";
import { useCart } from "../context/CartContext";
import useFetch from "../hooks/useFetch";
import { formatINR } from "../utils/format";
import DishCard from "../components/menu/DishCard";
import FoodImage from "../components/menu/FoodImage";
import Spinner from "../components/ui/Spinner";

const field =
  "rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100";

function categoryId(category) {
  return `menu-${category.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`;
}

export default function RestaurantDetail() {
  const { slug } = useParams();
  const {
    data: restaurant,
    loading,
    error,
  } = useFetch(() => getRestaurant(slug), [slug]);
  const { count, subtotal, items } = useCart();
  const [vegOnly, setVegOnly] = useState(false);
  const [popularOnly, setPopularOnly] = useState(false);
  const [search, setSearch] = useState("");
  const [sortBy, setSortBy] = useState("featured");

  const groups = useMemo(() => {
    const grouped = {};
    const query = search.trim().toLowerCase();
    const dishes = (restaurant?.dishes ?? [])
      .filter((dish) => !vegOnly || dish.is_veg)
      .filter((dish) => !popularOnly || dish.is_popular)
      .filter(
        (dish) =>
          !query ||
          [dish.name, dish.description, dish.category_name]
            .filter(Boolean)
            .some((value) => value.toLowerCase().includes(query)),
      )
      .sort((a, b) => {
        if (sortBy === "price-low") return Number(a.price) - Number(b.price);
        if (sortBy === "price-high") return Number(b.price) - Number(a.price);
        if (sortBy === "featured") {
          return Number(b.is_popular) - Number(a.is_popular);
        }
        return 0;
      });

    dishes.forEach((dish) => {
      (grouped[dish.category_name ?? "Others"] ??= []).push(dish);
    });
    return grouped;
  }, [restaurant, vegOnly, popularOnly, search, sortBy]);

  if (loading) return <Spinner />;
  if (error || !restaurant) {
    return (
      <div className="py-16 text-center">
        <h1 className="text-xl font-bold">Restaurant not found</h1>
        <p className="mt-2 text-gray-500">
          This restaurant may have been removed or is temporarily unavailable.
        </p>
        <Link
          to="/restaurants"
          className="mt-5 inline-flex rounded-lg bg-brand-600 px-5 py-2 font-semibold text-white hover:bg-brand-700"
        >
          Browse restaurants
        </Link>
      </div>
    );
  }

  const categories = Object.keys(groups);
  const restaurantCartCount =
    items.reduce(
      (total, item) =>
        total +
        (item.dish.restaurant === restaurant.id ? item.quantity : 0),
      0,
    );

  return (
    <div className="pb-24">
      <Link
        to="/restaurants"
        className="mb-4 inline-flex text-sm font-medium text-gray-500 hover:text-brand-600"
      >
        ← All restaurants
      </Link>

      <section className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-gray-100">
        <div className="relative h-48 bg-gradient-to-br from-orange-100 via-rose-50 to-amber-100 sm:h-64">
          <FoodImage
            imageUrl={restaurant.image_url}
            fallbackUrl={restaurant.local_image_url}
            alt={`${restaurant.name} restaurant`}
            className="h-full w-full object-cover"
          />
          {!restaurant.is_open && (
            <span className="absolute left-4 top-4 rounded-md bg-gray-900/85 px-3 py-1.5 text-sm font-semibold text-white">
              Currently closed
            </span>
          )}
        </div>

        <div className="p-5 sm:p-6">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h1 className="text-2xl font-extrabold sm:text-3xl">
                {restaurant.name}
              </h1>
              <p className="mt-1 text-gray-600">{restaurant.cuisine}</p>
            </div>
            <span className="inline-flex items-center gap-1 rounded-lg bg-green-600 px-2.5 py-1.5 text-sm font-bold text-white">
              <Star size={14} fill="currentColor" /> {restaurant.rating}
            </span>
          </div>

          {restaurant.description && (
            <p className="mt-3 max-w-3xl text-sm leading-6 text-gray-600">
              {restaurant.description}
            </p>
          )}

          <div className="mt-5 flex flex-wrap gap-x-6 gap-y-3 border-t border-gray-100 pt-4 text-sm text-gray-600">
            <span className="inline-flex items-center gap-2">
              <Clock size={16} className="text-brand-600" />
              {restaurant.delivery_time_min} min delivery
            </span>
            <span>
              Delivery fee{" "}
              <strong className="text-gray-900">
                {formatINR(restaurant.delivery_fee)}
              </strong>
            </span>
            <span>
              Min order{" "}
              <strong className="text-gray-900">
                {formatINR(restaurant.min_order)}
              </strong>
            </span>
            {restaurant.address && (
              <span className="inline-flex items-center gap-2">
                <MapPin size={16} className="text-brand-600" />
                {restaurant.address}
              </span>
            )}
          </div>
        </div>
      </section>

      <section className="mt-8" aria-labelledby="menu-heading">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 id="menu-heading" className="text-2xl font-extrabold">
              Menu
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Browse dishes and add your favourites to the cart.
            </p>
          </div>
          <span className="text-sm text-gray-500">
            {Object.values(groups).reduce(
              (total, dishes) => total + dishes.length,
              0,
            )}{" "}
            items
          </span>
        </div>

        <div className="mt-4 flex flex-col gap-3 rounded-xl bg-white p-3 ring-1 ring-gray-100 sm:flex-row">
          <label className="relative min-w-0 flex-1">
            <Search
              size={17}
              className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
            />
            <input
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search dishes..."
              aria-label="Search dishes"
              className={`${field} w-full pl-9 pr-10`}
            />
            {search && (
              <button
                type="button"
                onClick={() => setSearch("")}
                aria-label="Clear dish search"
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-700"
              >
                <X size={16} />
              </button>
            )}
          </label>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              aria-pressed={vegOnly}
              onClick={() => setVegOnly((value) => !value)}
              className={`rounded-lg border px-3 py-2 text-sm font-medium transition ${
                vegOnly
                  ? "border-green-600 bg-green-50 text-green-700"
                  : "border-gray-300 text-gray-600 hover:bg-gray-50"
              }`}
            >
              Veg only
            </button>
            <button
              type="button"
              aria-pressed={popularOnly}
              onClick={() => setPopularOnly((value) => !value)}
              className={`rounded-lg border px-3 py-2 text-sm font-medium transition ${
                popularOnly
                  ? "border-brand-600 bg-brand-50 text-brand-700"
                  : "border-gray-300 text-gray-600 hover:bg-gray-50"
              }`}
            >
              Popular
            </button>
            <label className="sr-only" htmlFor="menu-sort">
              Sort menu
            </label>
            <select
              id="menu-sort"
              value={sortBy}
              onChange={(event) => setSortBy(event.target.value)}
              className={field}
            >
              <option value="featured">Featured first</option>
              <option value="price-low">Price: low to high</option>
              <option value="price-high">Price: high to low</option>
            </select>
          </div>
        </div>

        {categories.length > 0 && (
          <nav
            aria-label="Menu categories"
            className="sticky top-24 z-20 -mx-4 mt-4 border-y border-gray-100 bg-white/95 px-4 py-2 shadow-sm backdrop-blur sm:top-[4.25rem] sm:mx-0 sm:rounded-xl sm:border"
          >
            <div className="mb-2 flex items-center justify-between gap-3">
              <span className="truncate font-semibold">{restaurant.name}</span>
              <span className="inline-flex shrink-0 items-center gap-1 rounded bg-green-600 px-1.5 py-0.5 text-xs font-bold text-white">
                <Star size={12} fill="currentColor" /> {restaurant.rating}
              </span>
            </div>
            <div className="flex gap-2 overflow-x-auto pb-1">
              {categories.map((category) => (
                <button
                  key={category}
                  type="button"
                  onClick={() =>
                    document
                      .getElementById(categoryId(category))
                      ?.scrollIntoView({ behavior: "smooth", block: "start" })
                  }
                  className="shrink-0 rounded-full border border-gray-200 px-4 py-2 text-sm font-medium text-gray-700 hover:border-brand-500 hover:text-brand-700"
                >
                  {category}
                  <span className="ml-1.5 text-gray-400">
                    {groups[category].length}
                  </span>
                </button>
              ))}
            </div>
          </nav>
        )}

        {categories.length === 0 ? (
          <div className="mt-5 rounded-2xl bg-white px-5 py-12 text-center ring-1 ring-gray-100">
            <Search className="mx-auto text-gray-300" size={32} />
            <h3 className="mt-3 font-semibold">No dishes match your filters</h3>
            <p className="mt-1 text-sm text-gray-500">
              Try a different search or turn off one of the filters.
            </p>
            <button
              type="button"
              onClick={() => {
                setSearch("");
                setVegOnly(false);
                setPopularOnly(false);
              }}
              className="mt-3 text-sm font-semibold text-brand-600 hover:text-brand-700"
            >
              Clear filters
            </button>
          </div>
        ) : (
          categories.map((category) => (
            <section
              key={category}
              id={categoryId(category)}
              className="mt-7 scroll-mt-48 sm:scroll-mt-40"
            >
              <h3 className="mb-3 text-lg font-bold">{category}</h3>
              <div className="grid gap-4 lg:grid-cols-2">
                {groups[category].map((dish) => (
                  <DishCard
                    key={dish.id}
                    dish={dish}
                    restaurant={restaurant}
                  />
                ))}
              </div>
            </section>
          ))
        )}
      </section>

      {count > 0 && (
        <div className="fixed inset-x-0 bottom-0 z-30 border-t border-gray-200 bg-white/95 p-3 shadow-lg backdrop-blur">
          <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-1">
            <div className="min-w-0">
              <p className="text-sm font-semibold">
                {count} item{count === 1 ? "" : "s"} · {formatINR(subtotal)}
              </p>
              {restaurantCartCount > 0 ? (
                <p className="truncate text-xs text-gray-500">
                  {restaurantCartCount} from {restaurant.name}
                </p>
              ) : (
                <p className="truncate text-xs text-gray-500">
                  Cart has items from another restaurant
                </p>
              )}
            </div>
            <Link
              to="/cart"
              className="inline-flex shrink-0 items-center gap-2 rounded-lg bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-brand-700"
            >
              <ShoppingBag size={16} />
              View cart
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
