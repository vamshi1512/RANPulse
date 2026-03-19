import { AlertTriangle, Inbox, LoaderCircle, RefreshCcw } from "lucide-react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

type StateTone = "loading" | "empty" | "error";

const iconTone: Record<StateTone, string> = {
  loading: "text-primary",
  empty: "text-slate-300",
  error: "text-danger",
};

export function ConsoleState({
  tone,
  title,
  description,
  actionLabel,
  onAction,
  className,
}: {
  tone: StateTone;
  title: string;
  description: string;
  actionLabel?: string;
  onAction?: () => void;
  className?: string;
}) {
  const Icon = tone === "loading" ? LoaderCircle : tone === "error" ? AlertTriangle : Inbox;

  return (
    <div className={cn("surface-panel flex min-h-[220px] flex-col items-center justify-center rounded-[28px] p-8 text-center", className)}>
      <div className={cn("flex h-14 w-14 items-center justify-center rounded-2xl border border-white/10 bg-white/[0.04]", iconTone[tone])}>
        <Icon className={cn("h-6 w-6", tone === "loading" && "animate-spin")} />
      </div>
      <div className="mt-5 font-display text-2xl text-white">{title}</div>
      <p className="mt-3 max-w-xl text-sm text-muted-foreground">{description}</p>
      {actionLabel && onAction ? (
        <Button className="mt-6" variant={tone === "error" ? "default" : "outline"} onClick={onAction}>
          <RefreshCcw className="mr-2 h-4 w-4" />
          {actionLabel}
        </Button>
      ) : null}
    </div>
  );
}

export function TableEmptyState({
  title,
  description,
}: {
  title: string;
  description: string;
}) {
  return (
    <div className="rounded-[24px] border border-dashed border-white/10 bg-white/[0.03] px-6 py-10 text-center">
      <div className="font-medium text-white">{title}</div>
      <p className="mt-2 text-sm text-muted-foreground">{description}</p>
    </div>
  );
}
