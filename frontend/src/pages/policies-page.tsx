import { useState } from "react";

import { ConsoleState } from "@/components/console-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  usePolicyQuery,
  useSimulationQuery,
  useUpdatePolicyMutation,
  useUpdateSimulationMutation,
} from "@/hooks/use-ranpulse";
import type { PolicyConfig, SimulationUpdatePayload } from "@/types/api";

const policyFields: Array<{ key: keyof PolicyConfig; label: string; description: string; step?: string }> = [
  { key: "scale_up_utilization_pct", label: "Scale Up Utilization", description: "Utilization threshold that triggers scale-out.", step: "0.1" },
  { key: "scale_down_utilization_pct", label: "Scale Down Utilization", description: "Floor below which capacity contraction is considered safe.", step: "0.1" },
  { key: "latency_threshold_ms", label: "Latency Threshold", description: "Latency trigger for incident creation and policy action.", step: "0.1" },
  { key: "packet_loss_threshold_pct", label: "Packet Loss Threshold", description: "Packet loss percentage tolerated before incidents fire.", step: "0.1" },
  { key: "congestion_threshold", label: "Congestion Threshold", description: "Composite congestion score watch line.", step: "0.1" },
  { key: "unhealthy_health_score", label: "Unhealthy Health Score", description: "Composite health level that marks a node unhealthy.", step: "0.1" },
  { key: "min_scale", label: "Minimum Scale", description: "Lowest replica or capacity step retained for a node." },
  { key: "max_scale", label: "Maximum Scale", description: "Upper scale guardrail for the simulator." },
  { key: "max_scale_step", label: "Maximum Scale Step", description: "Largest single adjustment allowed per tick." },
  { key: "cooldown_ticks", label: "Cooldown Ticks", description: "Ticks to wait before applying a second change." },
  { key: "routing_bias", label: "Routing Bias", description: "How aggressively the control plane rebalances traffic.", step: "0.01" },
];

const simulationFields: Array<{ key: keyof SimulationUpdatePayload; label: string; description: string; step?: string }> = [
  { key: "tick_interval_seconds", label: "Tick Interval", description: "Realtime cadence for the worker simulation loop.", step: "0.1" },
  { key: "retention_hours", label: "Retention Hours", description: "How much telemetry history remains queryable.", step: "1" },
  { key: "history_seed_points", label: "Seed History Points", description: "Historical samples preloaded on first boot.", step: "1" },
  { key: "global_noise", label: "Global Noise", description: "Deterministic variance applied to generated telecom traffic.", step: "0.01" },
];

export function PoliciesPage() {
  const policyQuery = usePolicyQuery();
  const simulationQuery = useSimulationQuery();
  const updatePolicy = useUpdatePolicyMutation();
  const updateSimulation = useUpdateSimulationMutation();
  const [policyForm, setPolicyForm] = useState<PolicyConfig | null>(null);
  const [simulationForm, setSimulationForm] = useState<SimulationUpdatePayload | null>(null);
  const editablePolicy = policyForm ?? (policyQuery.data ? { ...policyQuery.data } : null);
  const editableSimulation =
    simulationForm ??
    (simulationQuery.data
      ? {
          tick_interval_seconds: simulationQuery.data.tick_interval_seconds,
          retention_hours: simulationQuery.data.retention_hours,
          history_seed_points: simulationQuery.data.history_seed_points,
          global_noise: simulationQuery.data.global_noise,
        }
      : null);

  if (policyQuery.isError || simulationQuery.isError) {
    return (
      <ConsoleState
        tone="error"
        title="Policy controls are unavailable"
        description="The autoscaling thresholds or simulator configuration could not be fetched."
        actionLabel="Retry Policy Console"
        onAction={() => {
          void policyQuery.refetch();
          void simulationQuery.refetch();
        }}
      />
    );
  }

  return (
    <div className="grid gap-4">
      <PageHeader
        eyebrow="Policy Controls"
        title="Adjust autoscaling thresholds, congestion policies, and simulator retention settings."
        description="These values drive the control-plane decisions shown in the dashboard and scenario replay workflows."
      />
      <div className="grid gap-4 xl:grid-cols-2">
        <Panel title="Scaling and Alert Thresholds" description="Thresholds consumed by the simulated control plane.">
          {policyQuery.isPending || !editablePolicy ? (
            <ConsoleState
              tone="loading"
              title="Loading policy controls"
              description="Preparing autoscaling thresholds and alerting guardrails."
              className="min-h-[420px]"
            />
          ) : (
            <>
              <div className="grid gap-4 md:grid-cols-2">
                {policyFields.map((field) => (
                  <div key={field.key} className="grid gap-2 rounded-[22px] border border-white/10 bg-white/[0.03] p-4">
                    <label className="text-sm text-white">{field.label}</label>
                    <p className="text-xs text-muted-foreground">{field.description}</p>
                    <Input
                      type="number"
                      step={field.step ?? "1"}
                      value={String(editablePolicy[field.key])}
                      onChange={(event) =>
                        setPolicyForm((current) => ({
                          ...(current ?? editablePolicy),
                          [field.key]: Number(event.target.value),
                        }))
                      }
                    />
                  </div>
                ))}
              </div>
              {updatePolicy.error ? <div className="mt-4 text-sm text-danger">{updatePolicy.error.message}</div> : null}
              <Button className="mt-5" onClick={() => editablePolicy && updatePolicy.mutate(editablePolicy)} disabled={updatePolicy.isPending}>
                Save Policy
              </Button>
            </>
          )}
        </Panel>

        <Panel title="Simulator Parameters" description="Replay cadence, retention, and historical chart depth.">
          {simulationQuery.isPending || !editableSimulation ? (
            <ConsoleState
              tone="loading"
              title="Loading simulator controls"
              description="Preparing retention, replay cadence, and seed configuration."
              className="min-h-[420px]"
            />
          ) : (
            <>
              <div className="grid gap-4 md:grid-cols-2">
                {simulationFields.map((field) => (
                  <div key={field.key} className="grid gap-2 rounded-[22px] border border-white/10 bg-white/[0.03] p-4">
                    <label className="text-sm text-white">{field.label}</label>
                    <p className="text-xs text-muted-foreground">{field.description}</p>
                    <Input
                      type="number"
                      step={field.step ?? "1"}
                      value={String(editableSimulation[field.key])}
                      onChange={(event) =>
                        setSimulationForm((current) => ({
                          ...(current ?? editableSimulation),
                          [field.key]: Number(event.target.value),
                        }))
                      }
                    />
                  </div>
                ))}
              </div>
              {updateSimulation.error ? <div className="mt-4 text-sm text-danger">{updateSimulation.error.message}</div> : null}
              <Button className="mt-5" onClick={() => editableSimulation && updateSimulation.mutate(editableSimulation)} disabled={updateSimulation.isPending}>
                Save Simulation Settings
              </Button>
            </>
          )}
        </Panel>
      </div>
    </div>
  );
}
