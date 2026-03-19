import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { ConsoleState, TableEmptyState } from "@/components/console-state";
import { MetricCard } from "@/components/metric-card";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusBadge } from "@/components/status-badge";
import { Skeleton } from "@/components/ui/skeleton";
import { useLiveOverview, useOverviewQuery } from "@/hooks/use-ranpulse";
import { formatDateTime, formatRelative } from "@/lib/format";

const axisStyle = {
  stroke: "#64748b",
  fontSize: 12,
};

export function DashboardPage() {
  const overviewQuery = useOverviewQuery();
  const { overview: liveOverview, connectionState } = useLiveOverview(overviewQuery.data);
  const data = liveOverview ?? overviewQuery.data;

  if (overviewQuery.isPending && !data) {
    return (
      <div className="grid gap-4">
        <Skeleton className="h-40" />
        <div className="grid gap-4 xl:grid-cols-3">
          <Skeleton className="h-60" />
          <Skeleton className="h-60" />
          <Skeleton className="h-60" />
        </div>
      </div>
    );
  }

  if (overviewQuery.isError && !data) {
    return (
      <ConsoleState
        tone="error"
        title="Dashboard telemetry is unavailable"
        description="The operator overview could not be loaded. Check the API stack or retry the live dashboard query."
        actionLabel="Retry Dashboard"
        onAction={() => void overviewQuery.refetch()}
      />
    );
  }

  if (!data) {
    return (
      <ConsoleState
        tone="empty"
        title="No dashboard data is available yet"
        description="Seed data or the simulator worker has not produced a live overview payload."
      />
    );
  }

  return (
    <div className="grid gap-5">
      <PageHeader
        eyebrow="Realtime Network Operations"
        title="Cloud-native RAN observability with live telemetry, autoscaling actions, and incident posture."
        description="RANPulse streams simulated transport and service metrics into a control-plane dashboard tuned for operator workflows, capacity planning, and scenario replay."
        aside={
          <div className="rounded-[24px] border border-white/10 bg-white/[0.04] p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="text-xs uppercase tracking-[0.22em] text-muted-foreground">Active Scenario</div>
              <StatusBadge value={connectionState} />
            </div>
            <div className="mt-3 font-display text-2xl text-white">
              {data.active_scenario.scenario_slug ? data.active_scenario.scenario_slug.replaceAll("-", " ") : "baseline"}
            </div>
            <div className="mt-2 text-sm text-muted-foreground">Phase: {data.active_scenario.phase}</div>
            <div className="mt-2 flex items-center justify-between gap-3 text-sm">
              <span className="text-primary">{data.active_scenario.progress_pct.toFixed(0)}% progress</span>
              <span className="text-muted-foreground">Updated {formatRelative(data.generated_at)}</span>
            </div>
          </div>
        }
      />

      <div className="grid gap-4 xl:grid-cols-6">
        {data.overview_cards.map((metric) => (
          <MetricCard key={metric.label} metric={metric} />
        ))}
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.25fr_0.75fr]">
        <Panel
          title="Aggregate Throughput"
          description="User-plane throughput over the recent observation window."
          toolbar={<div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">6h trend window</div>}
        >
          <div className="h-[320px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.throughput_trend}>
                <defs>
                  <linearGradient id="throughputGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#14b8a6" stopOpacity={0.5} />
                    <stop offset="95%" stopColor="#14b8a6" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="timestamp" tickFormatter={formatDateTime} {...axisStyle} />
                <YAxis {...axisStyle} />
                <Tooltip
                  contentStyle={{ background: "#07111c", borderColor: "#1f2937", borderRadius: 16 }}
                  labelFormatter={(value) => formatDateTime(String(value))}
                />
                <Area type="monotone" dataKey="value" stroke="#14b8a6" fill="url(#throughputGradient)" strokeWidth={2.5} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Panel>

        <Panel
          title="Latency and Incident Pressure"
          description="Transport latency trend and incident creation volume."
          toolbar={<div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Auto bucketed every 15m</div>}
        >
          <div className="h-[320px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.latency_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="timestamp" tickFormatter={formatDateTime} {...axisStyle} />
                <YAxis {...axisStyle} />
                <Tooltip
                  contentStyle={{ background: "#07111c", borderColor: "#1f2937", borderRadius: 16 }}
                  labelFormatter={(value) => formatDateTime(String(value))}
                />
                <Line type="monotone" dataKey="value" stroke="#f59e0b" strokeWidth={2.5} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-3">
            <StatBlock label="Incident Events" value={String(data.active_incidents.length)} />
            <StatBlock label="Control Actions" value={String(data.recent_actions.length)} />
          </div>
        </Panel>
      </div>

      <div className="grid gap-4 xl:grid-cols-[0.85fr_1.15fr]">
        <Panel title="Regional Healthboard" description="Operator summary by region with utilization and open pressure.">
          {data.region_summary.length ? (
            <div className="grid gap-3">
              {data.region_summary.map((region) => (
                <div key={region.region} className="rounded-[22px] border border-white/10 bg-white/[0.04] p-4">
                  <div className="flex items-center justify-between gap-4">
                    <div>
                      <div className="font-display text-xl text-white">{region.region}</div>
                      <div className="mt-1 text-sm text-muted-foreground">{region.node_count} active nodes</div>
                    </div>
                    <StatusBadge value={region.open_incidents > 0 ? "degraded" : "healthy"} />
                  </div>
                  <div className="mt-4 grid grid-cols-3 gap-3">
                    <StatBlock label="Health" value={`${region.health_score.toFixed(0)}%`} compact />
                    <StatBlock label="Utilization" value={`${region.avg_utilization_pct.toFixed(0)}%`} compact />
                    <StatBlock label="Incidents" value={String(region.open_incidents)} compact />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <TableEmptyState title="No regional aggregates yet" description="Seeded metrics are required before the healthboard can render per-region summaries." />
          )}
        </Panel>

        <Panel title="Traffic Heatmap" description="Utilization, congestion, and health pressure per node.">
          {data.heatmap.length ? (
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {data.heatmap.map((cell) => (
                <div
                  key={cell.node_name}
                  className="rounded-[22px] border border-white/10 p-4"
                  style={{
                    background:
                      cell.congestion_score > 80
                        ? "linear-gradient(180deg, rgba(127, 29, 29, 0.18), rgba(15, 23, 42, 0.86))"
                        : cell.congestion_score > 65
                          ? "linear-gradient(180deg, rgba(120, 53, 15, 0.16), rgba(15, 23, 42, 0.82))"
                          : "linear-gradient(180deg, rgba(13, 148, 136, 0.12), rgba(15, 23, 42, 0.82))",
                  }}
                >
                  <div className="text-sm font-medium text-white">{cell.node_name}</div>
                  <div className="mt-1 text-xs uppercase tracking-[0.2em] text-muted-foreground">{cell.region}</div>
                  <div className="mt-4 grid gap-2 text-sm text-slate-300">
                    <div className="flex justify-between"><span>Utilization</span><span>{cell.utilization_pct.toFixed(0)}%</span></div>
                    <div className="flex justify-between"><span>Congestion</span><span>{cell.congestion_score.toFixed(0)}</span></div>
                    <div className="flex justify-between"><span>Health</span><span>{cell.health_score.toFixed(0)}%</span></div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <TableEmptyState title="No node pressure data yet" description="The heatmap will populate once the simulator publishes node utilization snapshots." />
          )}
        </Panel>
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.15fr_0.85fr]">
        <Panel title="Lowest Performing Nodes" description="Current ranking ordered by health score and congestion pressure.">
          {data.node_ranking.length ? (
            <div className="grid gap-3">
              {data.node_ranking.map((node) => (
                <div key={node.id} className="grid gap-3 rounded-[22px] border border-white/10 bg-white/[0.03] p-4 md:grid-cols-[1fr_auto] md:items-center">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <div className="font-medium text-white">{node.name}</div>
                      <StatusBadge value={node.status} />
                    </div>
                    <div className="mt-2 text-sm text-muted-foreground">{node.region}</div>
                  </div>
                  <div className="grid grid-cols-3 gap-3 text-right text-sm text-slate-300">
                    <div><div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Latency</div><div>{node.latency_ms.toFixed(1)} ms</div></div>
                    <div><div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Congestion</div><div>{node.congestion_score.toFixed(0)}</div></div>
                    <div><div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Health</div><div>{node.health_score.toFixed(0)}%</div></div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <TableEmptyState title="No degraded nodes ranked" description="Once node telemetry arrives, the dashboard will rank the weakest performers here." />
          )}
        </Panel>

        <div className="grid gap-4">
          <Panel title="Open Incidents" description="Threshold breaches and health regressions requiring attention.">
            {data.active_incidents.length ? (
              <div className="grid gap-3">
                {data.active_incidents.map((incident) => (
                  <div key={incident.id} className="rounded-[22px] border border-white/10 bg-white/[0.04] p-4">
                    <div className="flex flex-wrap items-center gap-2">
                      <StatusBadge value={incident.severity} />
                      <StatusBadge value={incident.status} />
                    </div>
                    <div className="mt-3 font-medium text-white">{incident.title}</div>
                    <div className="mt-2 text-sm text-muted-foreground">{incident.summary}</div>
                    <div className="mt-3 text-xs uppercase tracking-[0.18em] text-muted-foreground">
                      {incident.node_name ?? incident.region} • {formatRelative(incident.last_seen_at)}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <TableEmptyState title="No open incidents" description="The control plane currently sees a healthy incident posture across the seeded footprint." />
            )}
          </Panel>
          <Panel title="Recent Control Actions" description="Autoscaling, balancing, and replay-driven control-plane actions.">
            {data.recent_actions.length ? (
              <div className="grid gap-3">
                {data.recent_actions.map((action) => (
                  <div key={action.id} className="rounded-[22px] border border-white/10 bg-white/[0.04] p-4">
                    <div className="flex flex-wrap items-center gap-2">
                      <StatusBadge value={action.action_type} />
                      <StatusBadge value={action.outcome} />
                    </div>
                    <div className="mt-3 text-sm font-medium text-white">{action.reason}</div>
                    <div className="mt-2 text-sm text-muted-foreground">
                      {action.node_name ?? "global"} • {formatRelative(action.created_at)} • {action.previous_capacity} → {action.new_capacity}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <TableEmptyState title="No control actions yet" description="Autoscaling and rebalance decisions will appear here after threshold crossings or replay runs." />
            )}
          </Panel>
        </div>
      </div>
    </div>
  );
}

function StatBlock({ label, value, compact = false }: { label: string; value: string; compact?: boolean }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-slate-950/60 p-3">
      <div className="text-xs uppercase tracking-[0.18em] text-muted-foreground">{label}</div>
      <div className={`mt-2 font-display text-white ${compact ? "text-xl" : "text-2xl"}`}>{value}</div>
    </div>
  );
}
