import { cn } from "@/lib/utils";

const toneMap: Record<string, string> = {
  healthy: "bg-success/15 text-success",
  degraded: "bg-warning/15 text-warning",
  unhealthy: "bg-danger/15 text-danger",
  offline: "bg-danger/20 text-danger",
  running: "bg-primary/15 text-primary",
  completed: "bg-success/15 text-success",
  ready: "bg-info/15 text-info",
  connecting: "bg-warning/15 text-warning",
  streaming: "bg-success/15 text-success",
  snapshot: "bg-white/10 text-slate-300",
  critical: "bg-danger/15 text-danger",
  high: "bg-warning/15 text-warning",
  warning: "bg-warning/15 text-warning",
  open: "bg-danger/15 text-danger",
  acknowledged: "bg-info/15 text-info",
  resolved: "bg-success/15 text-success",
  success: "bg-success/15 text-success",
  simulated: "bg-info/15 text-info",
  failed: "bg-danger/15 text-danger",
  production: "bg-info/15 text-info",
  staging: "bg-warning/15 text-warning",
  lab: "bg-white/10 text-slate-300",
  operator: "bg-primary/15 text-primary",
  admin: "bg-accent/15 text-accent",
  observer: "bg-white/10 text-slate-300",
};

export function StatusBadge({ value, className }: { value: string; className?: string }) {
  const label = value.replaceAll("_", " ").replaceAll("-", " ");
  const dotTone =
    value === "healthy" || value === "resolved" || value === "success" || value === "completed" || value === "streaming"
      ? "bg-success"
      : value === "degraded" || value === "warning" || value === "high" || value === "connecting"
        ? "bg-warning"
        : value === "snapshot"
          ? "bg-slate-400"
          : "bg-current";

  return (
    <span
      className={cn(
        "inline-flex items-center gap-2 rounded-full border border-white/10 px-3 py-1 text-xs uppercase tracking-[0.2em] backdrop-blur-sm",
        toneMap[value] ?? "bg-white/10 text-slate-300",
        className,
      )}
    >
      <span className={cn("status-dot", dotTone)} />
      {label}
    </span>
  );
}
