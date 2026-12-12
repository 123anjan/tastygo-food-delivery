import {
  createContext,
  useContext,
  useEffect,
  useReducer,
  useState,
} from "react";
import ConfirmDialog from "../components/ui/ConfirmDialog";

const CartContext = createContext(null);
export const useCart = () => useContext(CartContext);

const KEY = "tastygo_cart";
const EMPTY = { restaurant: null, items: [] };

function load() {
  try {
    return JSON.parse(localStorage.getItem(KEY)) ?? EMPTY;
  } catch {
    return EMPTY;
  }
}

function reducer(state, action) {
  switch (action.type) {
    case "ADD":
    case "ADD_MANY": {
      const base =
        state.restaurant && state.restaurant.id !== action.restaurant.id
          ? EMPTY
          : state;
      const dishes = action.type === "ADD" ? [action.dish] : action.dishes;
      let items = [...base.items];
      for (const dish of dishes) {
        const found = items.some((item) => item.dish.id === dish.id);
        items = found
          ? items.map((item) =>
              item.dish.id === dish.id
                ? { ...item, quantity: Math.min(item.quantity + 1, 20) }
                : item,
            )
          : [...items, { dish, quantity: 1 }];
      }
      return { restaurant: action.restaurant, items };
    }
    case "SET_QTY": {
      const items = state.items
        .map((i) =>
          i.dish.id === action.id
            ? { ...i, quantity: Math.min(action.quantity, 20) }
            : i,
        )
        .filter((i) => i.quantity > 0);
      return items.length ? { ...state, items } : EMPTY;
    }
    case "CLEAR":
      return EMPTY;
    default:
      return state;
  }
}

export function CartProvider({ children }) {
  const [state, dispatch] = useReducer(reducer, undefined, load);
  const [pendingAdd, setPendingAdd] = useState(null);

  useEffect(() => {
    try {
      localStorage.setItem(KEY, JSON.stringify(state));
    } catch {
      /* storage blocked */
    }
  }, [state]);

  const queueAdd = (restaurant, dishes, onAdded) => {
    if (!dishes.length) return;
    const summary = {
      id: restaurant.id,
      slug: restaurant.slug,
      name: restaurant.name,
      delivery_fee: restaurant.delivery_fee,
      min_order: restaurant.min_order,
    };
    if (state.restaurant && state.restaurant.id !== restaurant.id) {
      setPendingAdd({ restaurant: summary, dishes, onAdded });
      return;
    }
    dispatch({
      type: "ADD_MANY",
      restaurant: summary,
      dishes,
    });
    onAdded?.();
  };

  const addItem = (restaurant, dish) => queueAdd(restaurant, [dish]);
  const addItems = (restaurant, dishes, onAdded) =>
    queueAdd(restaurant, dishes, onAdded);

  const confirmAddFromNewRestaurant = () => {
    if (!pendingAdd) return;
    const { restaurant, dishes, onAdded } = pendingAdd;
    dispatch({
      type: "ADD_MANY",
      restaurant,
      dishes,
    });
    setPendingAdd(null);
    onAdded?.();
  };

  const setQuantity = (id, quantity) =>
    dispatch({ type: "SET_QTY", id, quantity });
  const clear = () => dispatch({ type: "CLEAR" });

  // These totals are only a PREVIEW. The server recalculates the real ones.
  const count = state.items.reduce((n, i) => n + i.quantity, 0);
  const subtotal = state.items.reduce(
    (s, i) => s + Number(i.dish.price) * i.quantity,
    0,
  );
  const deliveryFee = state.items.length
    ? Number(state.restaurant.delivery_fee)
    : 0;
  const tax = Math.round(subtotal * 0.05 * 100) / 100;
  const total = subtotal + deliveryFee + tax;

  return (
    <CartContext.Provider
      value={{
        restaurant: state.restaurant,
        items: state.items,
        count,
        subtotal,
        deliveryFee,
        tax,
        total,
        addItem,
        addItems,
        setQuantity,
        clear,
      }}
    >
      {children}
      <ConfirmDialog
        open={Boolean(pendingAdd)}
        title="Replace your cart?"
        description={
          pendingAdd
            ? `Your cart has items from ${state.restaurant.name}. Clear it and add ${pendingAdd.dishes.length} dish${pendingAdd.dishes.length === 1 ? "" : "es"} from ${pendingAdd.restaurant.name}?`
            : ""
        }
        confirmLabel={
          pendingAdd?.dishes.length > 1
            ? "Clear cart & add dishes"
            : "Clear cart & add dish"
        }
        cancelLabel="Keep current cart"
        onConfirm={confirmAddFromNewRestaurant}
        onCancel={() => setPendingAdd(null)}
      />
    </CartContext.Provider>
  );
}
