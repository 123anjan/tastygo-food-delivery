import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { Check } from "lucide-react";
import toast from "react-hot-toast";
import { cancelOrder, getOrder } from "../api/orders";
import useFetch from "../hooks/useFetch";
import { getErrorMessage } from "../utils/errors";
import { formatDate, formatINR } from "../utils/format";
import Button from "../components/ui/Button";
import ConfirmDialog from "../components/ui/ConfirmDialog";
import Spinner from "../components/ui/Spinner";

const STEPS = [
  ["placed", "Placed"],
  ["confirmed", "Confirmed"],
  ["preparing", "Preparing"],
  ["out_for_delivery", "On the way"],
  ["delivered", "Delivered"],
];

export default function OrderDetail() {
  const { id } = useParams();
  const {
    data: order,
    loading,
    error,
    reload,
  } = useFetch(() => getOrder(id), [id]);
  const [showCancelConfirm, setShowCancelConfirm] = useState(false);
  const [cancelling, setCancelling] = useState(false);

  useEffect(() => {
    if (!order || ["delivered", "cancelled"].includes(order.status)) return;
    const timer = setInterval(reload, 15000);
    return () => clearInterval(timer);
  }, [order, reload]);

  if (loading && !order) return <Spinner />;
  if (error && !order)
    return <p className="py-10 text-center text-red-600">Order not found.</p>;

  const current = STEPS.findIndex(([key]) => key === order.status);

  const cancel = async () => {
    setCancelling(true);
    try {
      await cancelOrder(order.id);
      setShowCancelConfirm(false);
      toast.success("Order cancelled");
      reload();
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setCancelling(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-5">
      <div className="rounded-2xl bg-white p-6 ring-1 ring-gray-100">
        <h1 className="text-xl font-bold">
          Order #{order.id} · {order.restaurant_name}
        </h1>
        <p className="text-sm text-gray-500">{formatDate(order.created_at)}</p>

        {order.status === "pending_payment" ? (
          <p className="mt-5 rounded-lg bg-amber-50 p-3 text-amber-800">
            Payment is pending. Your order will be placed after payment is verified.
          </p>
        ) : order.status === "cancelled" ? (
          <p className="mt-5 rounded-lg bg-red-50 p-3 text-red-700">
            This order was cancelled.
          </p>
        ) : (
          <ol className="mt-6 flex">
            {STEPS.map(([key, label], i) => (
              <li
                key={key}
                className="flex flex-1 flex-col items-center text-center text-xs"
              >
                <span
                  className={`flex h-8 w-8 items-center justify-center rounded-full font-bold ${
                    i <= current
                      ? "bg-brand-600 text-white"
                      : "bg-gray-200 text-gray-500"
                  }`}
                >
                  {i < current ? <Check size={16} /> : i + 1}
                </span>
                <span
                  className={`mt-1 ${i === current ? "font-bold" : "text-gray-500"}`}
                >
                  {label}
                </span>
              </li>
            ))}
          </ol>
        )}
      </div>

      <div className="rounded-2xl bg-white p-6 ring-1 ring-gray-100">
        <h2 className="mb-3 font-bold">Items</h2>
        {order.items.map((it) => (
          <div key={it.id} className="flex justify-between py-1 text-sm">
            <span>
              {it.name} × {it.quantity}
            </span>
            <span>{formatINR(it.line_total)}</span>
          </div>
        ))}
        <div className="mt-3 space-y-1 border-t pt-3 text-sm">
          <div className="flex justify-between">
            <span>Subtotal</span>
            <span>{formatINR(order.subtotal)}</span>
          </div>
          {Number(order.discount) > 0 && (
            <div className="flex justify-between text-green-700">
              <span>
                {order.coupon_code
                  ? `Coupon (${order.coupon_code})`
                  : "Order discount"}
              </span>
              <span>-{formatINR(order.discount)}</span>
            </div>
          )}
          <div className="flex justify-between">
            <span>Delivery</span>
            <span>{formatINR(order.delivery_fee)}</span>
          </div>
          <div className="flex justify-between">
            <span>GST</span>
            <span>{formatINR(order.tax)}</span>
          </div>
          <div className="flex justify-between text-base font-bold">
            <span>Total</span>
            <span>{formatINR(order.total)}</span>
          </div>
        </div>
      </div>

      <div className="rounded-2xl bg-white p-6 text-sm ring-1 ring-gray-100">
        <p>
          <b>Deliver to:</b> {order.delivery_name}, {order.delivery_address},{" "}
          {order.delivery_city} - {order.delivery_pincode}
        </p>
        <p className="mt-1">
          <b>Payment:</b>{" "}
          {order.payment_method === "cod"
            ? "Cash on delivery"
            : order.payment_method === "demo"
              ? "Razorpay demo (no real charge)"
              : "Razorpay (test mode)"}{" "}
          ·{" "}
          {order.is_paid
            ? order.payment_method === "demo"
              ? "Demo paid"
              : "Paid"
            : order.payment_method === "cod"
              ? "Pay on delivery"
              : "Payment pending"}
        </p>
        {order.note && (
          <p className="mt-1">
            <b>Note:</b> {order.note}
          </p>
        )}
        {["placed", "pending_payment"].includes(order.status) && (
          <Button
            variant="outline"
            className="mt-4"
            aria-haspopup="dialog"
            aria-expanded={showCancelConfirm}
            onClick={() => setShowCancelConfirm(true)}
          >
            Cancel order
          </Button>
        )}
      </div>
      <ConfirmDialog
        open={showCancelConfirm}
        title="Cancel this order?"
        description={`Are you sure you want to cancel order #${order.id}? This action cannot be undone.`}
        confirmLabel="Yes, cancel order"
        cancelLabel="Keep order"
        busy={cancelling}
        onConfirm={cancel}
        onCancel={() => setShowCancelConfirm(false)}
      />
    </div>
  );
}
