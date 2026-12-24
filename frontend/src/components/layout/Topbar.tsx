import { ChevronDown, KeyRound, LogOut, Menu } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../../features/auth/AuthContext";
import { initials } from "../../utils/format";
import { Logo } from "../common/Logo";

export function Topbar({ onMenu }: { onMenu: () => void }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (!menuRef.current?.contains(e.target as Node)) setOpen(false);
    };
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  if (!user) return null;
  const roleNames = user.roles.map((r) => r.name).join(", ") || "No role assigned";

  const handleLogout = async () => {
    setOpen(false);
    await logout();
    navigate("/login", { replace: true });
  };

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-line bg-white/95 px-4 backdrop-blur sm:px-6">
      <div className="flex items-center gap-3">
        <button type="button" onClick={onMenu} aria-label="Open menu" className="rounded-md p-2 text-ink-soft hover:bg-surface lg:hidden">
          <Menu className="h-5 w-5" />
        </button>
        <div className="flex items-center gap-2 lg:hidden">
          <Logo className="h-7 w-7" />
          <span className="font-bold text-ink">MediCare HMS</span>
        </div>
      </div>

      <div className="relative" ref={menuRef}>
        <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          aria-haspopup="menu"
          aria-expanded={open}
          className="flex items-center gap-3 rounded-lg px-2 py-1.5 hover:bg-surface"
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-full bg-accent-100 text-sm font-semibold text-accent-700">
            {initials(user.full_name)}
          </span>
          <span className="hidden text-left sm:block">
            <span className="block text-sm font-semibold leading-tight text-ink">{user.full_name}</span>
            <span className="block text-xs text-ink-mute">{roleNames}</span>
          </span>
          <ChevronDown className="h-4 w-4 text-ink-mute" aria-hidden="true" />
        </button>

        {open && (
          <div role="menu" className="absolute right-0 mt-2 w-60 rounded-xl border border-line bg-white p-1.5 shadow-lg">
            <div className="border-b border-line px-3 py-2 sm:hidden">
              <p className="text-sm font-semibold">{user.full_name}</p>
              <p className="text-xs text-ink-mute">{roleNames}</p>
            </div>
            <p className="truncate px-3 pb-1 pt-2 text-xs text-ink-mute">{user.email}</p>
            <Link role="menuitem" to="/profile" onClick={() => setOpen(false)} className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm text-ink hover:bg-surface">
              <KeyRound className="h-4 w-4" aria-hidden="true" /> Profile and password
            </Link>
            <button role="menuitem" type="button" onClick={handleLogout} className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-ink hover:bg-surface">
              <LogOut className="h-4 w-4" aria-hidden="true" /> Sign out
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
