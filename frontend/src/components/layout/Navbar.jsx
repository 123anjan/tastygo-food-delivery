import { Link, NavLink } from "react-router-dom";
import { ShoppingBag, UtensilsCrossed } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { useCart } from "../../context/CartContext";
import Button from "../ui/Button";

export default function Navbar() {
  const { user, logout } = useAuth();
  const { count } = useCart();
  const linkClass = ({ isActive }) =>
    `text-sm font-medium ${isActive ? "text-brand-600" : "text-gray-600 hover:text-gray-900"}`;

  return (
    <header className="sticky top-0 z-40 border-b border-gray-100 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-y-2 px-4 py-3">
        <Link
          to="/"
          className="flex items-center gap-2 text-xl font-extrabold text-brand-600"
        >
          <UtensilsCrossed /> TastyGo
        </Link>

        {/* on phones this drops to its own row */}
        <nav className="order-last flex w-full justify-center gap-6 sm:order-0 sm:w-auto">
          <NavLink to="/" end className={linkClass}>
            Home
          </NavLink>
          <NavLink to="/restaurants" className={linkClass}>
            Restaurants
          </NavLink>
          {user && (
            <NavLink to="/orders" className={linkClass}>
              My orders
            </NavLink>
          )}
        </nav>

        <div className="flex items-center gap-3">
          <Link
            to="/cart"
            aria-label="Cart"
            className="relative rounded-lg p-2 hover:bg-gray-100"
          >
            <ShoppingBag size={22} />
            {count > 0 && (
              <span className="absolute -right-1 -top-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-brand-600 px-1 text-xs font-bold text-white">
                {count}
              </span>
            )}
          </Link>
          {user ? (
            <>
              <span className="hidden text-sm text-gray-700 md:inline">
                Hi, {user.first_name || "there"}
              </span>
              <Button variant="outline" onClick={logout}>
                Logout
              </Button>
            </>
          ) : (
            <Link to="/login">
              <Button>Login</Button>
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}
