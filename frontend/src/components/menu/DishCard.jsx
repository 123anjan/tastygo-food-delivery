import { useCart } from "../../context/CartContext";
import { formatINR } from "../../utils/format";
import FoodImage from "./FoodImage";
import Button from "../ui/Button";
import QuantityStepper from "../ui/QuantityStepper";
import VegBadge from "../ui/VegBadge";

export default function DishCard({
  dish,
  restaurant,
  showPromotions = false,
  selectable = false,
  selected = false,
  selectionDisabled = false,
  onSelectionChange,
}) {
  const { items, addItem, setQuantity } = useCart();
  const qty = items.find((i) => i.dish.id === dish.id)?.quantity ?? 0;
  const unavailable = !dish.is_available || !restaurant.is_open;
  const discountedPrice =
    Number(dish.price) * (1 - Number(dish.discount_percent ?? 0) / 100);

  return (
    <div className="flex gap-4 rounded-2xl bg-white p-4 ring-1 ring-gray-100">
      <div className="flex-1">
        <div className="flex items-center justify-between gap-2">
          <VegBadge isVeg={dish.is_veg} />
          {selectable && (
            <label className="inline-flex shrink-0 items-center gap-1.5 text-xs font-medium text-gray-600">
              <input
                type="checkbox"
                checked={selected}
                disabled={selectionDisabled}
                onChange={(event) => onSelectionChange(event.target.checked)}
                aria-label={`Select ${dish.name} from ${restaurant.name}`}
                className="rounded border-gray-300 text-brand-600 focus:ring-brand-500"
              />
              Select
            </label>
          )}
        </div>
        <h4 className="mt-1 font-semibold">{dish.name}</h4>
        {showPromotions ? (
          <div className="mt-1">
            <p className="text-xs text-gray-500">
              Menu price <span className="line-through">{formatINR(dish.price)}</span>
            </p>
            <p className="text-sm font-semibold text-green-700">
              {dish.discount_percent}% off · {formatINR(discountedPrice)}
            </p>
          </div>
        ) : (
          <p className="text-sm font-medium">{formatINR(dish.price)}</p>
        )}
        <p className="mt-1 line-clamp-2 text-sm text-gray-500">
          {dish.description}
        </p>
      </div>
      <div className="flex w-28 flex-col items-center gap-2">
        <FoodImage
          imageUrl={dish.image_url}
          fallbackUrl={dish.local_image_url}
          alt={dish.name}
          loading="lazy"
          className="h-24 w-28 rounded-xl bg-gray-100 object-cover"
        />
        {unavailable ? (
          <span className="text-xs text-gray-400">Unavailable</span>
        ) : qty === 0 ? (
          <Button variant="outline" onClick={() => addItem(restaurant, dish)}>
            Add
          </Button>
        ) : (
          <QuantityStepper
            value={qty}
            onChange={(v) => setQuantity(dish.id, v)}
          />
        )}
      </div>
    </div>
  );
}
