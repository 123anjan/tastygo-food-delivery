import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import {
  cancelOrder,
  completeDemoPayment,
  createOrder,
  getAddresses,
  getPaymentConfig,
  getQuote,
  verifyPayment,
} from "../api/orders";
import { useCart } from "../context/CartContext";
import useFetch from "../hooks/useFetch";
import { getErrorMessage } from "../utils/errors";
import AddressForm from "../components/checkout/AddressForm";
import Button from "../components/ui/Button";
import Spinner from "../components/ui/Spinner";
import { BillSummary } from "./Cart";

const loadRazorpay = () =>
  new Promise((resolve, reject) => {
    if (window.Razorpay) {
      resolve();
      return;
    }
    const script = document.createElement("script");
    script.src = "https://checkout.razorpay.com/v1/checkout.js";
    script.onload = () => resolve();
    script.onerror = () => {
      script.remove();
      reject(new Error("Unable to load Razorpay checkout. Please try again."));
    };
    document.body.appendChild(script);
  });

export default function Checkout() {
  const { restaurant, items, clear } = useCart();
  const navigate = useNavigate();
  const { data: addresses, loading, reload } = useFetch(getAddresses, []);
  const {
    data: paymentConfig,
    error: paymentConfigError,
    loading: paymentConfigLoading,
  } = useFetch(getPaymentConfig, []);
  const [chosenId, setChosenId] = useState(null);
  const [payment, setPayment] = useState("cod");
  const [note, setNote] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [placing, setPlacing] = useState(false);
  const [placed, setPlaced] = useState(false);
  const [couponInput, setCouponInput] = useState("");
  const [appliedCode, setAppliedCode] = useState("");

  const addressId = chosenId ?? addresses?.[0]?.id ?? null;

  // The cart as the server wants it: just dish ids and quantities
  const itemsPayload = items.map((i) => ({
    dish: i.dish.id,
    quantity: i.quantity,
  }));
  const payloadKey = JSON.stringify(itemsPayload);

  // Ask the server for the real bill whenever the cart or the coupon changes
  const { data: quote, error: quoteError } = useFetch(
    () =>
      items.length
        ? getQuote({
            restaurant: restaurant.id,
            items: itemsPayload,
            coupon_code: appliedCode,
          })
        : Promise.resolve(null),
    [restaurant?.id, payloadKey, appliedCode],
  );

  if (items.length === 0)
    return placed ? null : <Navigate to="/cart" replace />;

  const applyCoupon = async () => {
    const code = couponInput.trim();
    if (!code) return;
    try {
      // test the code first, so a bad code never breaks the bill
      const couponQuote = await getQuote({
        restaurant: restaurant.id,
        items: itemsPayload,
        coupon_code: code,
      });
      const appliedCoupon = couponQuote.coupon_code;
      setAppliedCode(appliedCoupon);
      if (appliedCoupon) {
        toast.success("Coupon applied!");
      } else {
        toast.success("Your automatic order discount is better; discounts don't stack.");
      }
    } catch (err) {
      toast.error(getErrorMessage(err));
    }
  };

  const removeCoupon = () => {
    setAppliedCode("");
    setCouponInput("");
  };

  const placeOrder = async () => {
    if (!addressId) return toast.error("Please select a delivery address");
    if (payment === "online" && !paymentConfig?.razorpay_enabled) {
      return toast.error("Online payment is unavailable. Choose cash on delivery.");
    }
    if (payment === "demo" && !paymentConfig?.demo_enabled) {
      return toast.error("Demo payment is only available in development.");
    }
    setPlacing(true);
    let pendingOrderId = null;
    try {
      if (payment === "online") await loadRazorpay();
      const result = await createOrder({
        restaurant: restaurant.id,
        address: addressId,
        payment_method: payment,
        note,
        coupon_code: appliedCode,
        items: itemsPayload,
      });
      if (payment === "cod") {
        setPlaced(true);
        clear();
        toast.success("Order placed!");
        navigate(`/orders/${result.id}`, { replace: true });
        return;
      }

      const { order } = result;
      pendingOrderId = order.id;
      if (payment === "demo") {
        await completeDemoPayment(order.id);
        setPlaced(true);
        clear();
        toast.success("Demo payment completed (no real charge).");
        navigate(`/orders/${order.id}`, { replace: true });
        return;
      }

      const gatewayPayment = result.payment;
      let verificationStarted = false;
      const checkout = new window.Razorpay({
        key: gatewayPayment.key_id,
        amount: gatewayPayment.amount,
        currency: gatewayPayment.currency,
        name: "TastyGo",
        description: `${restaurant.name} order #${order.id}`,
        order_id: gatewayPayment.razorpay_order_id,
        prefill: {
          name: addresses?.find((address) => address.id === addressId)?.full_name,
          contact: addresses?.find((address) => address.id === addressId)?.phone,
        },
        handler: async (response) => {
          verificationStarted = true;
          try {
            await verifyPayment(order.id, {
              razorpay_order_id: response.razorpay_order_id,
              razorpay_payment_id: response.razorpay_payment_id,
              razorpay_signature: response.razorpay_signature,
            });
            setPlaced(true);
            clear();
            toast.success("Payment verified and order placed!");
            navigate(`/orders/${order.id}`, { replace: true });
          } catch (err) {
            toast.error(getErrorMessage(err));
            navigate(`/orders/${order.id}`, { replace: true });
          }
        },
        modal: {
          ondismiss: async () => {
            if (verificationStarted) return;
            try {
              await cancelOrder(order.id);
            } catch (err) {
              toast.error(getErrorMessage(err));
            }
          },
        },
        theme: { color: "#e23744" },
      });
      checkout.on("payment.failed", (event) => {
        toast.error(event.error?.description || "Payment failed. You can retry.");
      });
      checkout.open();
    } catch (err) {
      if (pendingOrderId) {
        try {
          await cancelOrder(pendingOrderId);
        } catch (cancelError) {
          toast.error(getErrorMessage(cancelError));
        }
      }
      toast.error(getErrorMessage(err));
    } finally {
      setPlacing(false);
    }
  };

  const card = "rounded-2xl bg-white p-5 ring-1 ring-gray-100";

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="space-y-5 lg:col-span-2">
        <section className={card}>
          <h2 className="font-bold">1. Delivery address</h2>
          {loading && !addresses ? (
            <Spinner />
          ) : (
            <div className="mt-3 space-y-2">
              {addresses?.map((a) => (
                <label
                  key={a.id}
                  className="flex cursor-pointer gap-3 rounded-lg border p-3 has-[:checked]:border-brand-600 has-[:checked]:bg-brand-50"
                >
                  <input
                    type="radio"
                    name="address"
                    checked={addressId === a.id}
                    onChange={() => setChosenId(a.id)}
                  />
                  <span className="text-sm">
                    <b>{a.label}</b> · {a.full_name} · {a.phone}
                    <br />
                    {a.line1}, {a.city} - {a.pincode}
                  </span>
                </label>
              ))}
              {!showForm && (
                <Button variant="outline" onClick={() => setShowForm(true)}>
                  + Add new address
                </Button>
              )}
            </div>
          )}
          {showForm && (
            <AddressForm
              onCancel={() => setShowForm(false)}
              onSaved={(a) => {
                setShowForm(false);
                setChosenId(a.id);
                reload();
              }}
            />
          )}
        </section>

        <section className={card}>
          <h2 className="font-bold">2. Payment</h2>
          <div className="mt-3 space-y-2 text-sm">
            <label className="flex items-center gap-2">
              <input
                type="radio"
                checked={payment === "cod"}
                onChange={() => setPayment("cod")}
              />
              Cash on delivery
            </label>
            <label className="flex items-center gap-2">
              <input
                type="radio"
                checked={payment === "online"}
                disabled={!paymentConfig?.razorpay_enabled}
                onChange={() => setPayment("online")}
              />
              Razorpay (test mode)
            </label>
            {paymentConfig?.demo_enabled && (
              <label className="flex items-center gap-2">
                <input
                  type="radio"
                  checked={payment === "demo"}
                  onChange={() => setPayment("demo")}
                />
                Razorpay demo (simulation, no real charge)
              </label>
            )}
            {paymentConfig?.demo_enabled && payment === "demo" && (
              <p className="text-sm text-gray-500">
                This development-only option simulates a successful payment.
                It does not open Razorpay or charge money.
              </p>
            )}
            {paymentConfig?.razorpay_enabled === false && (
              <p className="text-sm text-gray-500">
                Online payment is unavailable. Add Razorpay test credentials to
                backend/.env and restart the backend. Cash on delivery is still
                available.
              </p>
            )}
            {paymentConfigLoading && !paymentConfig && (
              <p className="text-sm text-gray-500">
                Checking online payment availability...
              </p>
            )}
            {paymentConfigError && (
              <p className="text-sm text-red-700">
                Could not check online payment availability. Cash on delivery
                is still available.
              </p>
            )}
          </div>
        </section>

        <section className={card}>
          <h2 className="font-bold">3. Coupons & offers</h2>
          <div
            aria-live="polite"
            className="mt-3 rounded-xl border border-green-200 bg-green-50 p-4"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="rounded-md bg-green-700 px-2.5 py-1 text-sm font-extrabold text-white">
                50% OFF
              </span>
              <span className="text-sm font-semibold text-green-800">
                {quoteError
                  ? "Offer could not be calculated"
                  : quote?.coupon_code
                    ? `Coupon ${quote.coupon_code} gives a better discount`
                    : quote
                      ? "Applied automatically"
                      : "Calculating your offer..."}
              </span>
            </div>
            <p className="mt-2 text-sm text-green-900">
              The 50% offer applies to your food subtotal. It does not combine
              with other coupons.
            </p>
          </div>
          {appliedCode ? (
            <div className="mt-3 flex items-center justify-between rounded-lg bg-gray-50 p-3 text-sm text-gray-700">
              <span>
                <b>{appliedCode}</b> entered
              </span>
              <button
                onClick={removeCoupon}
                className="font-semibold underline"
              >
                Remove
              </button>
            </div>
          ) : (
            <div className="mt-3 flex gap-2">
              <input
                value={couponInput}
                onChange={(e) => setCouponInput(e.target.value)}
                placeholder="Have another coupon? Enter code"
                className="min-w-0 flex-1 rounded-lg border border-gray-300 px-3 py-2 text-sm uppercase"
              />
              <Button variant="outline" onClick={applyCoupon}>
                Apply
              </Button>
            </div>
          )}
        </section>

        <section className={card}>
          <h2 className="font-bold">4. Note for the restaurant (optional)</h2>
          <input
            maxLength={250}
            value={note}
            onChange={(e) => setNote(e.target.value)}
            placeholder="e.g. less spicy"
            className="mt-3 w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
          />
        </section>
      </div>

      <aside className={`${card} h-fit`}>
        <h2 className="mb-1 font-bold">Order summary</h2>
        <p className="mb-4 text-sm text-gray-500">
          {restaurant.name} · {items.length} item type(s)
        </p>
        <BillSummary bill={quote} />
        {quoteError && (
          <p className="mt-3 rounded-lg bg-red-50 p-2 text-sm text-red-700">
            {getErrorMessage(quoteError)}
          </p>
        )}
        <Button
          className="mt-4 w-full py-3"
          disabled={placing || !quote}
          onClick={placeOrder}
        >
          {placing
            ? payment === "demo"
              ? "Completing demo payment..."
              : payment === "online"
                ? "Opening secure checkout..."
                : "Placing order..."
            : payment === "online"
              ? "Continue to payment"
              : payment === "demo"
                ? "Complete demo payment"
                : "Place COD order"}
        </Button>
      </aside>
    </div>
  );
}
