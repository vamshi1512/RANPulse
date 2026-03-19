import {
  Activity,
  AlertTriangle,
  Clock3,
  Gauge,
  Layers3,
  LogOut,
  Network,
  RadioTower,
  Settings2,
  ShieldCheck,
} from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "@/auth/auth-provider";
import { StatusBadge } from "@/components/status-badge";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const navigation = [
  { to: "/app/dashboard", label: "Dashboard", icon: Gauge },
  { to: "/app/nodes", label: "Nodes", icon: Network },
  { to: "/app/incidents", label: "Incidents", icon: AlertTriangle },
  { to: "/app/scenarios", label: "Scenarios", icon: Layers3 },
  { to: "/app/policies", label: "Policies", icon: Settings2 },
  { to: "/app/admin", label: "Admin", icon: ShieldCheck, roles: ["admin"] },
];

export function AppShell() {
  const { session, logout } = useAuth();
  const role = session?.user.role ?? "observer";

  return (
    <div className="relative min-h-screen">
      <div className="pointer-events-none absolute inset-0 hero-grid animate-pulse-grid opacity-20" />
      <div className="relative mx-auto flex min-h-screen max-w-[1680px] flex-col gap-4 px-4 py-4 lg:flex-row lg:px-6">
        <aside className="surface-panel-elevated flex flex-col gap-6 p-5 lg:min-h-[calc(100vh-2rem)] lg:w-[300px]">
          <div className="space-y-4">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-teal-300 to-cyan-500 text-slate-950 shadow-glow">
                <RadioTower className="h-6 w-6" />
              </div>
              <div>
                <div className="font-display text-xl text-white">RANPulse</div>
                <div className="text-sm text-muted-foreground">Cloud RAN control plane</div>
              </div>
            </div>
            <div className="rounded-[24px] border border-primary/15 bg-primary/10 p-4">
              <div className="flex items-center gap-2 text-sm font-medium text-primary">
                <Activity className="h-4 w-4" />
                Realtime emulator online
              </div>
              <p className="mt-3 text-sm text-slate-200">
                Live traffic, autoscaling, incident generation, and scenario replay are all wired into a shared operator console.
              </p>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="rounded-[20px] border border-white/10 bg-white/[0.04] p-4">
                <div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Coverage</div>
                <div className="mt-2 font-display text-2xl text-white">4 regions</div>
              </div>
              <div className="rounded-[20px] border border-white/10 bg-white/[0.04] p-4">
                <div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Mode</div>
                <div className="mt-2 font-display text-2xl text-white">Live demo</div>
              </div>
            </div>
          </div>

          <nav className="grid gap-2">
            {navigation
              .filter((item) => !item.roles || item.roles.includes(role))
              .map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={({ isActive }) =>
                    cn(
                      "flex items-center gap-3 rounded-2xl border px-4 py-3 text-sm transition",
                      isActive
                        ? "border-primary/20 bg-primary/10 text-white"
                        : "border-transparent text-muted-foreground hover:border-white/10 hover:bg-white/5 hover:text-white",
                    )
                  }
                >
                  <item.icon className="h-4 w-4" />
                  {item.label}
                </NavLink>
              ))}
          </nav>

          <div className="rounded-[24px] border border-white/10 bg-white/[0.04] p-4">
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <Clock3 className="h-4 w-4" />
              Current shift summary
            </div>
            <div className="mt-4 grid gap-3 text-sm text-slate-200">
              <div className="flex items-center justify-between gap-3">
                <span>Seeded scenarios</span>
                <span className="text-primary">4 templates</span>
              </div>
              <div className="flex items-center justify-between gap-3">
                <span>RBAC mode</span>
                <span className="text-accent">{role}</span>
              </div>
              <div className="flex items-center justify-between gap-3">
                <span>Control plane</span>
                <span className="text-success">policy active</span>
              </div>
            </div>
          </div>

          <div className="mt-auto rounded-[24px] border border-white/10 bg-white/[0.04] p-4">
            <div className="text-sm text-muted-foreground">Signed in</div>
            <div className="mt-2 font-medium text-white">{session?.user.full_name}</div>
            <div className="text-sm text-muted-foreground">{session?.user.email}</div>
            <div className="mt-4 flex items-center justify-between gap-3">
              <StatusBadge value={role} />
              <Button variant="ghost" size="sm" onClick={logout}>
                <LogOut className="mr-2 h-4 w-4" />
                Sign out
              </Button>
            </div>
          </div>
        </aside>

        <main className="flex-1 pb-10">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
