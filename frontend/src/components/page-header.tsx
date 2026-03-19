import { motion } from "framer-motion";

export function PageHeader({
  eyebrow,
  title,
  description,
  aside,
}: {
  eyebrow: string;
  title: string;
  description: string;
  aside?: React.ReactNode;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      className="surface-panel grid gap-4 p-6 lg:grid-cols-[1fr_auto] lg:items-start"
    >
      <div>
        <div className="text-xs uppercase tracking-[0.32em] text-primary/70">{eyebrow}</div>
        <h1 className="mt-3 max-w-3xl font-display text-3xl text-white lg:text-4xl">{title}</h1>
        <p className="mt-3 max-w-2xl text-sm text-muted-foreground lg:text-base">{description}</p>
      </div>
      {aside ? <div className="lg:min-w-[240px]">{aside}</div> : null}
    </motion.div>
  );
}
