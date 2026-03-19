import { motion } from "framer-motion";

import type { MetricCard as MetricCardType } from "@/types/api";

const toneBorder: Record<string, string> = {
  success: "border-success/20",
  warning: "border-warning/20",
  danger: "border-danger/20",
  info: "border-info/20",
};

export function MetricCard({ metric }: { metric: MetricCardType }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      className={`metric-sheen relative overflow-hidden rounded-[28px] border p-5 ${toneBorder[metric.tone] ?? "border-white/10"}`}
    >
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-white/35 to-transparent" />
      <div className="text-xs uppercase tracking-[0.25em] text-muted-foreground">{metric.label}</div>
      <div className="mt-4 font-display text-3xl text-white">{metric.value}</div>
      <div className="mt-2 min-h-[2.5rem] text-sm text-slate-300">{metric.helper}</div>
      <div className="mt-6 text-xs uppercase tracking-[0.18em] text-primary/80">{metric.change}</div>
    </motion.div>
  );
}
