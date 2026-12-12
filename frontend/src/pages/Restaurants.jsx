import { useState } from "react";
import { Navigate, useSearchParams } from "react-router-dom";
import { getCategories, getDishes, getRestaurants } from "../api/menu";
import useFetch from "../hooks/useFetch";
import { CUISINES, SORT_OPTIONS } from "../utils/constants";
import DishSearchResults from "../components/menu/DishSearchResults";
import RestaurantCard from "../components/restaurant/RestaurantCard";
import Button from "../components/ui/Button";
import Spinner from "../components/ui/Spinner";

const field = "rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm";
const DISH_SORT_OPTIONS = [
  { value: "name", label: "Dish name" },
  { value: "price", label: "Price: low to high" },
  { value: "-price", label: "Price: high to low" },
];

export default function Restaurants() {
  const [params, setParams] = useSearchParams(); // filters live in the URL, so links can be shared
  const search = params.get("search") ?? "";
  const cuisine = params.get("cuisine") ?? "";
  const ordering = params.get("ordering") ?? "-rating";
  const page = Number(params.get("page") ?? 1);
  const dishOrdering = DISH_SORT_OPTIONS.some((option) => option.value === ordering)
    ? ordering
    : "name";
  const restaurantOrdering = SORT_OPTIONS.some((option) => option.value === ordering)
    ? ordering
    : "-rating";
  const sortOptions = search ? DISH_SORT_OPTIONS : SORT_OPTIONS;
  const sortValue = search ? dishOrdering : restaurantOrdering;
  const [text, setText] = useState(search);
  const { data: categories } = useFetch(getCategories, []);

  const { data, loading, error } = useFetch(
    () =>
      getRestaurants({
        search: search || undefined,
        cuisine: cuisine || undefined,
        ordering: restaurantOrdering,
        page,
      }),
    [search, cuisine, ordering, page],
  );
  const {
    data: dishData,
    loading: dishLoading,
    error: dishError,
  } = useFetch(
    () =>
      search
        ? getDishes({
            search,
            restaurant__cuisine: cuisine || undefined,
            ordering: dishOrdering,
            page,
          })
        : Promise.resolve(null),
    [search, cuisine, dishOrdering, page],
  );
  const hasDishResults = Boolean(
    search && !dishLoading && dishData?.count > 0,
  );

  const isCategorySearch = categories?.some(
    (category) =>
      category.name.trim().toLowerCase() === search.trim().toLowerCase(),
  );
  if (isCategorySearch && cuisine) {
    const next = new URLSearchParams(params);
    next.delete("cuisine");
    next.delete("page");
    return <Navigate to={`/restaurants?${next.toString()}`} replace />;
  }

  const update = (key, value) => {
    const next = new URLSearchParams(params);
    value ? next.set(key, value) : next.delete(key);
    if (key !== "page") next.delete("page"); // new filter -> back to page 1
    setParams(next);
  };

  const clearFilters = () => {
    const next = new URLSearchParams(params);
    next.delete("search");
    next.delete("cuisine");
    next.delete("page");
    setText("");
    setParams(next);
  };

  return (
    <div>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          update("search", text.trim());
        }}
        className="mb-6 flex flex-wrap gap-3"
      >
        <input
          className={`${field} min-w-52 flex-1`}
          placeholder="Search restaurants or dishes..."
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <select
          className={field}
          value={cuisine}
          onChange={(e) => update("cuisine", e.target.value)}
        >
          <option value="">All cuisines</option>
          {CUISINES.map((c) => (
            <option key={c}>{c}</option>
          ))}
        </select>
        <select
          className={field}
          value={sortValue}
          onChange={(e) => update("ordering", e.target.value)}
        >
          {sortOptions.map((o) => (
            <option key={o.value} value={o.value}>
              {o.label}
            </option>
          ))}
        </select>
        <Button>Search</Button>
      </form>

      {loading || (search && dishLoading) ? (
        <Spinner />
      ) : hasDishResults ? (
        <DishSearchResults
          data={dishData}
          search={search}
          page={page}
          onPageChange={(nextPage) => update("page", String(nextPage))}
        />
      ) : (error || (dishError && !data?.results?.length)) ? (
        <p className="py-10 text-center text-red-600">
          Could not load search results.
        </p>
      ) : data.results.length === 0 ? (
        <div className="py-10 text-center">
          <p className="text-gray-500">
            No restaurants found. Try another search or clear the filters.
          </p>
          <Button
            variant="outline"
            className="mt-3"
            onClick={clearFilters}
          >
            Clear filters
          </Button>
        </div>
      ) : (
        <>
          {search && (
            <p className="mb-4 text-sm text-gray-500">
              No matching dishes found. Restaurants matching “{search}”:
            </p>
          )}
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {data.results.map((r) => (
              <RestaurantCard key={r.id} restaurant={r} />
            ))}
          </div>
          <div className="mt-8 flex items-center justify-center gap-4">
            <Button
              variant="outline"
              disabled={!data.previous}
              onClick={() => update("page", String(page - 1))}
            >
              ← Prev
            </Button>
            <span className="text-sm text-gray-500">Page {page}</span>
            <Button
              variant="outline"
              disabled={!data.next}
              onClick={() => update("page", String(page + 1))}
            >
              Next →
            </Button>
          </div>
        </>
      )}
    </div>
  );
}
