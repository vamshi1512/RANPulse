import { useState } from "react";

import { ConsoleState, TableEmptyState } from "@/components/console-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusBadge } from "@/components/status-badge";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { useLaunchScenarioMutation, useScenarioRunsQuery, useScenarioTemplatesQuery } from "@/hooks/use-ranpulse";
import { formatRelative } from "@/lib/format";

export function ScenariosPage() {
  const [notes, setNotes] = useState("Replay from operator console");
  const templatesQuery = useScenarioTemplatesQuery();
  const runsQuery = useScenarioRunsQuery();
  const launch = useLaunchScenarioMutation();

  if (templatesQuery.isError || runsQuery.isError) {
    return (
      <ConsoleState
        tone="error"
        title="Scenario replay controls are unavailable"
        description="The template catalog or replay history query failed before the scenario console could render."
        actionLabel="Retry Replay Console"
        onAction={() => {
          void templatesQuery.refetch();
          void runsQuery.refetch();
        }}
      />
    );
  }

  return (
    <div className="grid gap-4">
      <PageHeader
        eyebrow="Scenario Replay"
        title="Launch deterministic telecom scenarios and compare control-plane outcomes."
        description="Prebuilt scenarios cover metro peaks, failover events, and signaling storms with timeline phases and replay summaries."
      />
      <Panel title="Launch Controls" description="Replay a predefined scenario against the live simulator.">
        <Textarea value={notes} onChange={(event) => setNotes(event.target.value)} />
        {launch.error ? <div className="mt-3 text-sm text-danger">{launch.error.message}</div> : null}
      </Panel>
      <div className="grid gap-4 xl:grid-cols-[1.1fr_0.9fr]">
        <Panel title="Scenario Catalog" description="Deterministic scenario templates tuned for operator demos.">
          {templatesQuery.isPending ? (
            <ConsoleState
              tone="loading"
              title="Loading scenario templates"
              description="Preparing deterministic replay templates and timeline definitions."
              className="min-h-[340px]"
            />
          ) : templatesQuery.data?.items.length ? (
            <div className="grid gap-4 md:grid-cols-2">
              {templatesQuery.data.items.map((scenario) => (
                <div key={scenario.slug} className="rounded-[24px] border border-white/10 bg-white/[0.04] p-5">
                  <div className="flex items-center justify-between gap-3">
                    <div className="font-display text-xl text-white">{scenario.name}</div>
                    <StatusBadge value={scenario.region_scope} className="capitalize" />
                  </div>
                  <p className="mt-3 text-sm text-muted-foreground">{scenario.description}</p>
                  <div className="mt-4 flex flex-wrap gap-2">
                    {scenario.tags.map((tag) => (
                      <StatusBadge key={tag} value={tag} className="capitalize" />
                    ))}
                  </div>
                  <div className="mt-4 rounded-[20px] border border-white/10 bg-slate-950/50 p-4 text-sm text-slate-300">
                    {scenario.timeline.map((phase) => (
                      <div key={phase.label} className="flex justify-between py-1">
                        <span>{phase.label}</span>
                        <span>{phase.duration}s</span>
                      </div>
                    ))}
                  </div>
                  <Button className="mt-4 w-full" onClick={() => launch.mutate({ slug: scenario.slug, notes })} disabled={launch.isPending}>
                    Launch {scenario.name}
                  </Button>
                </div>
              ))}
            </div>
          ) : (
            <TableEmptyState title="No scenario templates available" description="Seed or register at least one scenario template to use replay mode." />
          )}
        </Panel>

        <Panel title="Recent Replays" description="Current and historical scenario runs with quick comparison metrics.">
          {runsQuery.isPending ? (
            <ConsoleState
              tone="loading"
              title="Loading replay history"
              description="Fetching recent deterministic drill runs and comparison snapshots."
              className="min-h-[340px]"
            />
          ) : runsQuery.data?.items.length ? (
            <div className="grid gap-3">
              {runsQuery.data.items.map((run) => (
                <div key={run.id} className="rounded-[24px] border border-white/10 bg-white/[0.04] p-5">
                  <div className="flex items-center justify-between gap-3">
                    <div className="font-medium text-white">{run.scenario_slug}</div>
                    <StatusBadge value={run.status} />
                  </div>
                  <div className="mt-3 text-sm text-muted-foreground">{formatRelative(run.started_at)}</div>
                  <div className="mt-4 grid grid-cols-2 gap-3">
                    <InfoValue label="Latency" value={String(run.comparison.avg_latency_ms ?? "--")} />
                    <InfoValue label="Health" value={String(run.comparison.avg_health_score ?? "--")} />
                    <InfoValue label="Throughput" value={String(run.comparison.throughput_gbps ?? "--")} />
                    <InfoValue label="Actions" value={String(run.comparison.control_actions ?? "--")} />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <TableEmptyState title="No replay history yet" description="Run a deterministic scenario to capture before-and-after control-plane comparisons." />
          )}
        </Panel>
      </div>
    </div>
  );
}

function InfoValue({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-slate-950/60 p-3">
      <div className="text-xs uppercase tracking-[0.18em] text-muted-foreground">{label}</div>
      <div className="mt-2 font-display text-xl text-white">{value}</div>
    </div>
  );
}
