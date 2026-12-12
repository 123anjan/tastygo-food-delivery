import { Link, useNavigate } from "react-router-dom";
import FoodImage from "../components/menu/FoodImage";
import { useCart } from "../context/CartContext";
import { formatINR } from "../utils/format";
import Button from "../components/ui/Button";
import QuantityStepper from "../components/ui/QuantityStepper";
import VegBadge from "../components/ui/VegBadge";

export function BillSummary({ bill }) {
  const cart = useCart();
  // At checkout we pass the server's bill; on the cart page we show a local estimate
  const b = bill ?? {
    subtotal: cart.subtotal,
    delivery_fee: cart.deliveryFee,
    discount: 0,
    tax: cart.tax,
    total: cart.total,
  };
  const row = "flex justify-between text-sm";
  return (
    <div className="space-y-2">
      <div className={row}>
        <span>Subtotal</span>
        <span>{formatINR(b.subtotal)}</span>
      </div>
      {Number(b.discount) > 0 && (
        <div className={`${row} text-green-700`}>
          <span>{b.discount_label || (b.coupon_code ? `Coupon (${b.coupon_code})` : "Order discount")}</span>
          <span>-{formatINR(b.discount)}</span>
        </div>
      )}
      <div className={row}>
        <span>Delivery fee</span>
        <span>{formatINR(b.delivery_fee)}</span>
      </div>
      <div className={row}>
        <span>GST (5%)</span>
        <span>{formatINR(b.tax)}</span>
      </div>
      <div className="flex justify-between border-t pt-2 font-bold">
        <span>Total</span>
        <span>{formatINR(b.total)}</span>
      </div>
    </div>
  );
}

export default function Cart() {
  const { restaurant, items, subtotal, setQuantity, clear } = useCart();
  const navigate = useNavigate();

  if (items.length === 0) {
    return (
      <div className="py-20 text-center">
        <h1 className="text-xl font-bold">Your cart is empty</h1>
        <p className="mt-1 text-gray-500">
          Add something tasty from a restaurant.
        </p>
        <Link
          to="/restaurants"
          className="mt-5 inline-block rounded-lg bg-brand-600 px-5 py-2 font-semibold text-white"
        >
          Browse restaurants
        </Link>
      </div>
    );
  }

  const minOrder = Number(restaurant.min_order);
  const belowMin = subtotal < minOrder;

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="space-y-3 lg:col-span-2">
        <div className="flex items-center justify-between">
          <h1 className="text-xl font-bold">
            Your order from{" "}
            <Link
              className="text-brand-600"
              to={`/restaurants/${restaurant.slug}`}
            >
              {restaurant.name}
            </Link>
          </h1>
          <button
            onClick={clear}
            className="text-sm text-gray-500 hover:text-red-600"
          >
            Clear cart
          </button>
        </div>
        {items.map(({ dish, quantity }) => (
          <div
            key={dish.id}
            className="flex items-center gap-4 rounded-2xl bg-white p-4 ring-1 ring-gray-100"
          >
            <FoodImage
              imageUrl={dish.image_url}
              fallbackUrl={dish.local_image_url}
              alt=""
              className="h-16 w-16 rounded-lg object-cover"
            />
            <div className="flex-1">
              <VegBadge isVeg={dish.is_veg} />
              <p className="font-semibold">{dish.name}</p>
              <p className="text-sm text-gray-500">{formatINR(dish.price)}</p>
            </div>
            <QuantityStepper
              value={quantity}
              onChange={(v) => setQuantity(dish.id, v)}
            />
            <p className="w-20 text-right font-semibold">
              {formatINR(Number(dish.price) * quantity)}
            </p>
          </div>
        ))}
      </div>

      <aside className="h-fit rounded-2xl bg-white p-5 ring-1 ring-gray-100">
        <h2 className="mb-4 font-bold">Bill details</h2>
        <BillSummary />
        {belowMin && (
          <p className="mt-3 rounded-lg bg-yellow-50 p-2 text-sm text-yellow-800">
            Minimum order is {formatINR(minOrder)}. Add{" "}
            {formatINR(minOrder - subtotal)} more.
          </p>
        )}
        <Button
          className="mt-4 w-full py-3"
          disabled={belowMin}
          onClick={() => navigate("/checkout")}
        >
          Proceed to checkout
        </Button>
      </aside>
    </div>
  );
}
