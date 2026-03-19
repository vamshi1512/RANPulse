import { motion } from "framer-motion";
import { ArrowRight, Network, RadioTower, ShieldCheck, Sparkles, Waves } from "lucide-react";
import { Link } from "react-router-dom";

import { Button } from "@/components/ui/button";

const capabilities = [
  "Realtime telecom traffic emulation with deterministic replayable scenarios",
  "Control-plane autoscaling, routing actions, and congestion policy simulation",
  "Operator-grade incident handling, node registry, audit, and admin controls",
];

export function LandingPage() {
  return (
    <div className="relative overflow-hidden">
      <div className="pointer-events-none absolute inset-0 hero-grid opacity-25" />
      <div className="relative mx-auto max-w-[1440px] px-4 py-6 lg:px-6 lg:py-8">
        <header className="surface-panel flex items-center justify-between px-5 py-4">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-teal-300 to-cyan-500 text-slate-950 shadow-glow">
              <RadioTower className="h-5 w-5" />
            </div>
            <div>
              <div className="font-display text-xl text-white">RANPulse</div>
              <div className="text-sm text-muted-foreground">Realtime telecom operations portfolio system</div>
            </div>
          </div>
          <Button asChild className="rounded-full px-5">
            <Link to="/login">Enter Console</Link>
          </Button>
        </header>

        <section className="mt-6 grid gap-6 lg:grid-cols-[1.15fr_0.85fr]">
          <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="surface-panel p-8 lg:p-10">
            <div className="inline-flex items-center gap-2 rounded-full border border-primary/15 bg-primary/10 px-4 py-2 text-xs uppercase tracking-[0.25em] text-primary">
              <Sparkles className="h-3.5 w-3.5" />
              Premium Cloud RAN Demo
            </div>
            <h1 className="mt-6 max-w-4xl font-display text-4xl text-white lg:text-6xl">
              Realtime telecom traffic emulation paired with a cloud-native control plane dashboard.
            </h1>
            <p className="mt-5 max-w-2xl text-base text-slate-300 lg:text-lg">
              RANPulse simulates cell and service traffic, tracks latency, throughput, jitter, packet loss, congestion,
              autoscaling actions, and health signals, then surfaces them in a NOC-style operator console.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Button asChild className="rounded-full px-6">
                <Link to="/login">
                  Launch Demo
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Link>
              </Button>
              <Button asChild variant="outline" className="rounded-full border-white/15 bg-white/5 px-6">
                <a href="#capabilities">Explore Architecture</a>
              </Button>
            </div>
            <div className="mt-10 grid gap-4 md:grid-cols-3">
              {[
                ["4", "regions online"],
                ["12", "seeded nodes"],
                ["24/7", "operator posture"],
              ].map(([value, label]) => (
                <div key={label} className="rounded-[24px] border border-white/10 bg-white/[0.04] p-4">
                  <div className="font-display text-3xl text-white">{value}</div>
                  <div className="mt-2 text-sm text-muted-foreground">{label}</div>
                </div>
              ))}
            </div>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="grid gap-6">
            <div className="surface-panel p-6">
              <div className="flex items-center gap-3 text-primary">
                <Waves className="h-5 w-5" />
                <span className="text-xs uppercase tracking-[0.24em]">Live Telemetry</span>
              </div>
              <div className="mt-4 grid gap-3">
                {["Throughput", "Latency", "Jitter", "Packet Loss", "Congestion", "Scale Status"].map((item) => (
                  <div key={item} className="flex items-center justify-between rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3">
                    <span className="text-sm text-slate-300">{item}</span>
                    <span className="text-xs uppercase tracking-[0.2em] text-primary">streaming</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="surface-panel p-6">
              <div className="flex items-center gap-3 text-accent">
                <ShieldCheck className="h-5 w-5" />
                <span className="text-xs uppercase tracking-[0.24em]">Demo Access</span>
              </div>
              <div className="mt-4 space-y-3 text-sm">
                <Credential email="admin@ranpulse.dev" password="Admin123!" />
                <Credential email="operator@ranpulse.dev" password="Operator123!" />
                <Credential email="observer@ranpulse.dev" password="Observer123!" />
              </div>
            </div>
          </motion.div>
        </section>

        <section id="capabilities" className="mt-6 grid gap-6 lg:grid-cols-[0.85fr_1.15fr]">
          <div className="surface-panel p-6">
            <div className="flex items-center gap-3 text-info">
              <Network className="h-5 w-5" />
              <span className="text-xs uppercase tracking-[0.24em]">Architecture Focus</span>
            </div>
            <div className="mt-5 rounded-[24px] border border-white/10 bg-slate-950/60 p-5 font-mono text-sm text-slate-300">
              API + worker runtime
              <br />
              NATS event bus
              <br />
              Redis hot state
              <br />
              PostgreSQL history
              <br />
              React operator console
            </div>
          </div>
          <div className="surface-panel p-6">
            <div className="text-xs uppercase tracking-[0.24em] text-primary/75">What It Demonstrates</div>
            <div className="mt-4 grid gap-4 md:grid-cols-3">
              {capabilities.map((capability) => (
                <div key={capability} className="rounded-[24px] border border-white/10 bg-white/[0.04] p-5 text-sm text-slate-300">
                  {capability}
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}

function Credential({ email, password }: { email: string; password: string }) {
  return (
    <div className="rounded-[22px] border border-white/10 bg-white/[0.04] p-4">
      <div className="font-medium text-white">{email}</div>
      <div className="mt-1 text-muted-foreground">{password}</div>
    </div>
  );
}
