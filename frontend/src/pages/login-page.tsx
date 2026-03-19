import { useState } from "react";
import { Activity, LockKeyhole, RadioTower } from "lucide-react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "@/auth/auth-provider";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export function LoginPage() {
  const navigate = useNavigate();
  const { login, error, clearError } = useAuth();
  const [email, setEmail] = useState("admin@ranpulse.dev");
  const [password, setPassword] = useState("Admin123!");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setSubmitting(true);
    clearError();
    try {
      await login(email, password);
      navigate("/app/dashboard");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="mx-auto flex min-h-screen max-w-[1440px] items-center px-4 py-6 lg:px-6">
      <div className="grid w-full gap-6 lg:grid-cols-[0.95fr_1.05fr]">
        <section className="surface-panel-elevated p-8 lg:p-10">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-teal-300 to-cyan-500 text-slate-950 shadow-glow">
              <RadioTower className="h-5 w-5" />
            </div>
            <div>
              <div className="font-display text-2xl text-white">RANPulse Console</div>
              <div className="text-sm text-muted-foreground">Operator authentication gateway</div>
            </div>
          </div>
          <div className="mt-8 rounded-[28px] border border-primary/15 bg-primary/10 p-5">
            <div className="flex items-center gap-2 text-primary">
              <Activity className="h-4 w-4" />
              <span className="text-xs uppercase tracking-[0.24em]">Live Platform Status</span>
            </div>
            <p className="mt-3 text-sm text-slate-200">
              Seeded nodes, incidents, policy controls, and scenario replays are preloaded. Sign in to inspect the control plane.
            </p>
          </div>
          <div className="mt-8 grid gap-4 md:grid-cols-3">
            {[
              ["admin@ranpulse.dev", "Admin123!"],
              ["operator@ranpulse.dev", "Operator123!"],
              ["observer@ranpulse.dev", "Observer123!"],
            ].map(([demoEmail, demoPassword]) => (
              <button
                key={demoEmail}
                type="button"
                onClick={() => {
                  setEmail(demoEmail);
                  setPassword(demoPassword);
                }}
                className="rounded-[24px] border border-white/10 bg-white/[0.04] p-4 text-left transition hover:bg-white/[0.07]"
              >
                <div className="text-sm font-medium text-white">{demoEmail}</div>
                <div className="mt-2 text-xs uppercase tracking-[0.22em] text-muted-foreground">{demoPassword}</div>
              </button>
            ))}
          </div>
        </section>

        <section className="surface-panel p-8 lg:p-10">
          <div className="flex items-center gap-3 text-primary">
            <LockKeyhole className="h-5 w-5" />
            <span className="text-xs uppercase tracking-[0.28em]">Protected Access</span>
          </div>
          <h1 className="mt-4 font-display text-4xl text-white">Authenticate into the control plane.</h1>
          <p className="mt-3 text-sm text-muted-foreground">
            Role-aware access gates policy editing, incident acknowledgment, audit history, and simulator controls.
          </p>

          <form className="mt-8 grid gap-5" onSubmit={handleSubmit}>
            <div className="grid gap-2">
              <label className="text-sm text-muted-foreground">Email</label>
              <Input value={email} onChange={(event) => setEmail(event.target.value)} />
            </div>
            <div className="grid gap-2">
              <label className="text-sm text-muted-foreground">Password</label>
              <Input type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
            </div>
            {error ? <div className="rounded-2xl border border-danger/20 bg-danger/10 px-4 py-3 text-sm text-danger">{error}</div> : null}
            <Button type="submit" disabled={submitting} className="h-12 rounded-2xl text-base">
              {submitting ? "Signing In..." : "Access Console"}
            </Button>
          </form>
        </section>
      </div>
    </div>
  );
}
