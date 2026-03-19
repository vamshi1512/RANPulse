import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useParams } from "react-router-dom";

import { ConsoleState, TableEmptyState } from "@/components/console-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusBadge } from "@/components/status-badge";
import { Skeleton } from "@/components/ui/skeleton";
import { useNodeQuery } from "@/hooks/use-ranpulse";
import { formatDateTime, formatRelative } from "@/lib/format";

const axisStyle = {
  stroke: "#64748b",
  fontSize: 12,
};

export function NodeDetailPage() {
  const { nodeId } = useParams();
  const nodeQuery = useNodeQuery(nodeId);
  const { data } = nodeQuery;

  if (nodeQuery.isPending && !data) {
    return <Skeleton className="h-[420px]" />;
  }

  if (nodeQuery.isError) {
    return (
      <ConsoleState
        tone="error"
        title="Node detail could not be loaded"
        description="The requested node record or its latest telemetry history is unavailable."
        actionLabel="Retry Node Query"
        onAction={() => void nodeQuery.refetch()}
      />
    );
  }

  if (!data) {
    return (
      <ConsoleState
        tone="empty"
        title="Node data is unavailable"
        description="The selected node could not be resolved from the registry."
      />
    );
  }

  return (
    <div className="grid gap-4">
      <PageHeader
        eyebrow="Node Detail"
        title={`${data.name} in ${data.region}`}
        description={`Vendor ${data.vendor} • ${data.site_code} • ${data.labels.cluster ?? "telecom cluster"}`}
        aside={<StatusBadge value={data.status} />}
      />

      <div className="grid gap-4 lg:grid-cols-4">
        {[
          ["Current Scale", String(data.current_scale)],
          ["Health", `${data.health_score.toFixed(0)}%`],
          ["Capacity", `${data.capacity} Mbps`],
          ["Priority", data.priority],
        ].map(([label, value]) => (
          <div key={label} className="metric-sheen rounded-[26px] border border-white/10 p-5">
            <div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">{label}</div>
            <div className="mt-3 font-display text-3xl text-white">{value}</div>
          </div>
        ))}
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.1fr_0.9fr]">
        <Panel title="Traffic History" description="Throughput and latency over recent metric samples.">
          {data.metric_history.length ? (
            <div className="h-[320px]">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.metric_history}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="recorded_at" tickFormatter={formatDateTime} {...axisStyle} />
                  <YAxis yAxisId="left" {...axisStyle} />
                  <YAxis yAxisId="right" orientation="right" {...axisStyle} />
                  <Tooltip
                    contentStyle={{ background: "#07111c", borderColor: "#1f2937", borderRadius: 16 }}
                    labelFormatter={(value) => formatDateTime(String(value))}
                  />
                  <Line yAxisId="left" type="monotone" dataKey="throughput_mbps" stroke="#14b8a6" strokeWidth={2.4} dot={false} />
                  <Line yAxisId="right" type="monotone" dataKey="latency_ms" stroke="#f59e0b" strokeWidth={2.4} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <TableEmptyState title="No traffic history available" description="The simulator has not persisted any recent metric samples for this node." />
          )}
        </Panel>

        <Panel title="Recent Actions" description="Latest autoscaling and balancing decisions affecting this node.">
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
                    {formatRelative(action.created_at)} • {action.previous_capacity} → {action.new_capacity}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <TableEmptyState title="No recent actions" description="This node has not triggered any recent autoscaling or rebalancing activity." />
          )}
        </Panel>
      </div>

      <Panel title="Recent Incidents" description="Incident history associated with this node.">
        {data.recent_incidents.length ? (
          <div className="grid gap-3 md:grid-cols-2">
            {data.recent_incidents.map((incident) => (
              <div key={incident.id} className="rounded-[22px] border border-white/10 bg-white/[0.04] p-4">
                <div className="flex flex-wrap items-center gap-2">
                  <StatusBadge value={incident.severity} />
                  <StatusBadge value={incident.status} />
                </div>
                <div className="mt-3 font-medium text-white">{incident.title}</div>
                <div className="mt-2 text-sm text-muted-foreground">{formatRelative(incident.last_seen_at)}</div>
              </div>
            ))}
          </div>
        ) : (
          <TableEmptyState title="No incidents recorded" description="This node currently has a clean incident history across the retained telemetry window." />
        )}
      </Panel>
    </div>
  );
}
