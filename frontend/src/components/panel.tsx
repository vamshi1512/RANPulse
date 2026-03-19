import { cn } from "@/lib/utils";

export function Panel({
  title,
  description,
  children,
  className,
  toolbar,
}: {
  title: string;
  description?: string;
  children: React.ReactNode;
  className?: string;
  toolbar?: React.ReactNode;
}) {
  return (
    <section className={cn("surface-panel relative overflow-hidden p-5 lg:p-6", className)}>
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-primary/50 to-transparent" />
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="font-display text-xl text-white">{title}</h2>
          {description ? <p className="mt-2 text-sm text-muted-foreground">{description}</p> : null}
        </div>
        {toolbar ? <div className="shrink-0">{toolbar}</div> : null}
      </div>
      <div className="mt-5">{children}</div>
    </section>
  );
}
