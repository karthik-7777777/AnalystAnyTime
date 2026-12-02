import { Link } from "@tanstack/react-router";
import { LayoutDashboard, LineChart, Sparkles, Settings, Activity, Menu, X, PanelLeftClose, PanelLeftOpen } from "lucide-react";
import { useEffect, useState } from "react";

const DESKTOP_COLLAPSED_KEY = "analystanytime-sidebar-collapsed";

const nav = [
  { to: "/", label: "Home", icon: LayoutDashboard },
  { to: "/analysis", label: "Data Analysis", icon: LineChart },
  { to: "/cleaning", label: "Data Cleaning", icon: Sparkles },
  { to: "/settings", label: "Settings", icon: Settings },
] as const;

export function Logo() {
  return (
    <div className="flex items-center gap-2.5">
      <div className="grid h-9 w-9 place-items-center rounded-lg bg-primary text-primary-foreground shadow-glow">
        <Activity className="h-5 w-5" />
      </div>
      <span className="font-display text-lg font-semibold tracking-tight">
        Analyst<span className="text-primary">AnyTime</span>
      </span>
    </div>
  );
}

export function Sidebar() {
  const [open, setOpen] = useState(false);
  // Collapsed state for the persistent desktop sidebar; read from storage
  // after mount so SSR/hydration stays consistent.
  const [collapsed, setCollapsed] = useState(false);

  useEffect(() => {
    try {
      setCollapsed(window.localStorage.getItem(DESKTOP_COLLAPSED_KEY) === "1");
    } catch {
      // storage unavailable — keep the default expanded state
    }
  }, []);

  const toggleCollapsed = () => {
    setCollapsed((prev) => {
      const next = !prev;
      try {
        window.localStorage.setItem(DESKTOP_COLLAPSED_KEY, next ? "1" : "0");
      } catch {
        // ignore persistence failures
      }
      return next;
    });
  };

  const links = (onNavigate?: () => void) => (
    <nav className="mt-8 flex flex-col gap-1">
      {nav.map(({ to, label, icon: Icon }) => (
        <Link
          key={to}
          to={to}
          onClick={onNavigate}
          activeOptions={{ exact: true }}
          className="flex items-center gap-3 rounded-md px-3 py-2 text-sm text-sidebar-foreground/70 transition-colors hover:bg-sidebar-accent hover:text-sidebar-foreground"
          activeProps={{ className: "!bg-sidebar-accent !text-sidebar-foreground font-medium" }}
        >
          <Icon className="h-4 w-4" />
          {label}
        </Link>
      ))}
    </nav>
  );

  return (
    <>
      {/* Mobile / tablet top bar: only the collapse/expand control for the side drawer */}
      <header className="sticky top-0 z-30 flex items-center justify-between border-b border-sidebar-border bg-sidebar px-4 py-3 text-sidebar-foreground lg:hidden">
        <Logo />
        <button
          aria-label={open ? "Collapse navigation" : "Expand navigation"}
          aria-expanded={open}
          onClick={() => setOpen(!open)}
          className="grid h-9 w-9 place-items-center rounded-md border border-sidebar-border transition-colors hover:bg-sidebar-accent"
        >
          {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </header>

      {/* Backdrop */}
      {open && (
        <button
          aria-label="Close navigation"
          onClick={() => setOpen(false)}
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
        />
      )}

      {/* Slide-in side drawer for mobile and tablet */}
      <aside
        className={`fixed left-0 top-0 z-50 flex h-full w-64 flex-col border-r border-sidebar-border bg-sidebar p-5 text-sidebar-foreground transition-transform duration-300 ease-in-out lg:hidden ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between">
          <Logo />
        </div>
        {links(() => setOpen(false))}
        <p className="mt-auto text-xs text-sidebar-foreground/50">AI-powered data analysis</p>
      </aside>

      {/* Persistent desktop sidebar, collapsible on desktop */}
      <aside
        className={`hidden w-64 shrink-0 flex-col border-r border-sidebar-border bg-sidebar p-5 text-sidebar-foreground lg:flex ${
          collapsed ? "lg:hidden" : ""
        }`}
      >
        <div className="flex items-start justify-between">
          <Logo />
          <button
            aria-label="Hide navigation panel"
            onClick={toggleCollapsed}
            title="Hide navigation panel"
            className="grid h-9 w-9 place-items-center rounded-md border border-sidebar-border text-sidebar-foreground/70 transition-colors hover:bg-sidebar-accent hover:text-sidebar-foreground"
          >
            <PanelLeftClose className="h-5 w-5" />
          </button>
        </div>
        {links()}
        <p className="mt-auto text-xs text-sidebar-foreground/50">AI-powered data analysis</p>
      </aside>

      {/* Floating control to bring the desktop sidebar back when hidden */}
      {collapsed && (
        <button
          aria-label="Show navigation panel"
          onClick={toggleCollapsed}
          title="Show navigation panel"
          className="fixed left-4 top-4 z-30 hidden h-10 w-10 place-items-center rounded-md border border-sidebar-border bg-sidebar text-sidebar-foreground shadow-md transition-colors hover:bg-sidebar-accent lg:grid"
        >
          <PanelLeftOpen className="h-5 w-5" />
        </button>
      )}
    </>
  );
}
