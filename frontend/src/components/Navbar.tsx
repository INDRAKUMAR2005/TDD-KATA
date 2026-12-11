import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  CalendarCheck,
  LogOut,
  Moon,
  ShieldCheck,
  Sun,
  Ticket,
  User as UserIcon,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import { Button } from "./ui/Button";

export function Navbar() {
  const { user, isAdmin, logout } = useAuth();
  const { isDark, toggleTheme } = useTheme();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const navClass = ({ isActive }: { isActive: boolean }) =>
    `inline-flex items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-medium transition-colors ${
      isActive
        ? "bg-brand-50 text-brand-700 dark:bg-brand-600/20 dark:text-brand-100"
        : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
    }`;

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/70 bg-white/80 backdrop-blur-md dark:border-slate-800/80 dark:bg-slate-950/80">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
        <div className="flex items-center gap-6">
          <Link to="/" className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-600 text-white shadow-sm">
              <Ticket className="h-5 w-5" />
            </span>
            <span className="font-display text-lg font-extrabold tracking-tight text-slate-900 dark:text-white">
              TicketBooking
            </span>
          </Link>

          <nav className="hidden items-center gap-1 sm:flex">
            <NavLink to="/" end className={navClass}>
              Events
            </NavLink>
            <NavLink to="/bookings" className={navClass}>
              <CalendarCheck className="h-4 w-4" />
              My Bookings
            </NavLink>
            <NavLink to="/profile" className={navClass}>
              <UserIcon className="h-4 w-4" />
              Profile
            </NavLink>
            {isAdmin ? (
              <NavLink to="/admin" className={navClass}>
                <ShieldCheck className="h-4 w-4" />
                Admin
              </NavLink>
            ) : null}
          </nav>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={isDark ? "Switch to light mode" : "Switch to dark mode"}
            className="rounded-xl p-2 text-slate-600 transition hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
          >
            {isDark ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
          </button>

          {user ? (
            <div className="flex items-center gap-3">
              <span className="hidden text-sm font-medium text-slate-700 dark:text-slate-200 md:inline">
                {user.name}
              </span>
              <Button variant="secondary" size="sm" onClick={handleLogout}>
                <LogOut className="h-4 w-4" />
                <span className="hidden sm:inline">Logout</span>
              </Button>
            </div>
          ) : null}
        </div>
      </div>

      <nav className="flex items-center justify-around gap-1 border-t border-slate-100 px-3 py-2 dark:border-slate-800 sm:hidden">
        <NavLink to="/" end className={navClass}>
          Events
        </NavLink>
        <NavLink to="/bookings" className={navClass}>
          My Bookings
        </NavLink>
        <NavLink to="/profile" className={navClass}>
          Profile
        </NavLink>
        {isAdmin ? (
          <NavLink to="/admin" className={navClass}>
            Admin
          </NavLink>
        ) : null}
      </nav>
    </header>
  );
}
