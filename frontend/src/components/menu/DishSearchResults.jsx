import { useMemo, useState } from "react";
import { Clock, Star } from "lucide-react";
import { Link } from "react-router-dom";
import { useCart } from "../../context/CartContext";
import { formatINR } from "../../utils/format";
import Button from "../ui/Button";
import DishCard from "./DishCard";
import FoodImage from "./FoodImage";

export default function DishSearchResults({
  data,
  search,
  page,
  onPageChange,
}) {
  const { addItems } = useCart();
  const [selection, setSelection] = useState({
    restaurant: null,
    dishes: [],
  });
  const selectedRestaurant = selection.restaurant;
  const selectedDishes = selection.dishes;

  const restaurants = useMemo(() => {
    const groups = new Map();
    for (const dish of data.results) {
      const restaurant = dish.restaurant_details;
      if (!groups.has(restaurant.id)) {
        groups.set(restaurant.id, { restaurant, dishes: [] });
      }
      groups.get(restaurant.id).dishes.push(dish);
    }
    return Array.from(groups.values());
  }, [data.results]);

  const setDishSelected = (restaurant, dish, selected) => {
    setSelection((current) => {
      if (selected) {
        if (current.restaurant && current.restaurant.id !== restaurant.id) {
          return current;
        }
        return {
          restaurant: current.restaurant ?? restaurant,
          dishes: current.dishes.some((item) => item.id === dish.id)
            ? current.dishes
            : [...current.dishes, dish],
        };
      }

      const dishes = current.dishes.filter((item) => item.id !== dish.id);
      return {
        restaurant: dishes.length ? current.restaurant : null,
        dishes,
      };
    });
  };

  const clearSelection = () =>
    setSelection({ restaurant: null, dishes: [] });

  return (
    <section className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold">
          Dishes matching “{search}”
        </h1>
        <p className="mt-1 text-sm text-gray-500">
          {data.count} dish{data.count === 1 ? "" : "es"} found
        </p>
      </div>

      <div className="rounded-xl border border-green-100 bg-green-50 p-4 text-sm font-semibold text-green-900">
        50% off matching dishes at every restaurant. Discount is applied
        automatically at checkout.
      </div>
      <p className="text-sm text-gray-600">
        Select multiple dishes from one restaurant to add them together.
      </p>
      {selectedDishes.length > 0 && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-white p-4 shadow-sm ring-1 ring-brand-100">
          <p className="text-sm font-semibold text-gray-800">
            {selectedDishes.length} dish{selectedDishes.length === 1 ? "" : "es"}{" "}
            selected from {selectedRestaurant.name}
          </p>
          <div className="flex gap-2">
            <Button variant="outline" onClick={clearSelection}>
              Clear
            </Button>
            <Button
              onClick={() =>
                addItems(selectedRestaurant, selectedDishes, clearSelection)
              }
            >
              Add selected dishes
            </Button>
          </div>
        </div>
      )}

      {restaurants.map(({ restaurant, dishes }) => (
        <section
          key={restaurant.id}
          className="space-y-3 rounded-2xl bg-gray-50 p-4 ring-1 ring-gray-200"
        >
          <Link
            to={`/restaurants/${restaurant.slug}`}
            className="flex items-center gap-3 rounded-xl bg-white p-3 transition hover:shadow-sm"
          >
            <FoodImage
              imageUrl={restaurant.image_url}
              fallbackUrl={restaurant.local_image_url}
              alt={`${restaurant.name} restaurant`}
              loading="lazy"
              className="h-16 w-16 shrink-0 rounded-lg object-cover"
            />
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="font-bold">{restaurant.name}</h2>
                <span className="inline-flex items-center gap-1 rounded bg-green-600 px-1.5 py-0.5 text-xs font-bold text-white">
                  <Star size={12} fill="currentColor" /> {restaurant.rating}
                </span>
                {!restaurant.is_open && (
                  <span className="text-xs font-semibold text-red-600">
                    Closed
                  </span>
                )}
              </div>
              <p className="mt-1 text-sm text-gray-500">
                {restaurant.cuisine}
              </p>
              <p className="mt-1 flex flex-wrap items-center gap-x-3 text-xs text-gray-500">
                <span className="inline-flex items-center gap-1">
                  <Clock size={13} /> {restaurant.delivery_time_min} min
                </span>
                <span>Delivery {formatINR(restaurant.delivery_fee)}</span>
              </p>
            </div>
          </Link>

          <div className="space-y-3">
            {dishes.map((dish) => (
              <DishCard
                key={dish.id}
                dish={dish}
                restaurant={restaurant}
                showPromotions
                selectable
                selected={selectedDishes.some((item) => item.id === dish.id)}
                selectionDisabled={
                  Boolean(
                    selectedRestaurant &&
                      selectedRestaurant.id !== restaurant.id,
                  ) ||
                  !restaurant.is_open ||
                  !dish.is_available
                }
                onSelectionChange={(selected) =>
                  setDishSelected(restaurant, dish, selected)
                }
              />
            ))}
          </div>
        </section>
      ))}

      <div className="flex items-center justify-center gap-4 pt-2">
        <button
          type="button"
          className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50"
          disabled={!data.previous}
          onClick={() => onPageChange(page - 1)}
        >
          ← Prev
        </button>
        <span className="text-sm text-gray-500">Page {page}</span>
        <button
          type="button"
          className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50"
          disabled={!data.next}
          onClick={() => onPageChange(page + 1)}
        >
          Next →
        </button>
      </div>
    </section>
  );
}
