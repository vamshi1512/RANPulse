import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { ConsoleState, TableEmptyState } from "@/components/console-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusBadge } from "@/components/status-badge";
import { Input } from "@/components/ui/input";
import { useNodesQuery } from "@/hooks/use-ranpulse";
import { formatCompact } from "@/lib/format";

export function NodesPage() {
  const navigate = useNavigate();
  const [search, setSearch] = useState("");
  const [region, setRegion] = useState("");
  const params = new URLSearchParams();
  if (search) params.set("q", search);
  if (region) params.set("region", region);
  const nodesQuery = useNodesQuery(params);

  if (nodesQuery.isError) {
    return (
      <ConsoleState
        tone="error"
        title="Node registry could not be loaded"
        description="The registry query failed before the operator inventory view could render."
        actionLabel="Retry Registry"
        onAction={() => void nodesQuery.refetch()}
      />
    );
  }

  return (
    <div className="grid gap-4">
      <PageHeader
        eyebrow="Node Registry"
        title="Inspect simulated cells, distributed units, control units, and RIC services."
        description="The registry exposes site metadata, health, capacity, live pressure metrics, and open incident counts for each seeded node."
      />
      <Panel
        title="Node Inventory"
        description="Search by name or region and drill into individual node behavior."
        toolbar={<div className="text-xs uppercase tracking-[0.18em] text-muted-foreground">{nodesQuery.data?.total ?? 0} registered nodes</div>}
      >
        <div className="mb-4 grid gap-3 md:grid-cols-2">
          <Input placeholder="Search node, site code, or region" value={search} onChange={(event) => setSearch(event.target.value)} />
          <Input placeholder="Filter by region" value={region} onChange={(event) => setRegion(event.target.value)} />
        </div>
        {nodesQuery.isPending ? (
          <ConsoleState
            tone="loading"
            title="Loading node inventory"
            description="Pulling the current seeded footprint, site metadata, and latest cell telemetry."
            className="min-h-[320px]"
          />
        ) : nodesQuery.data?.items.length ? (
          <div className="overflow-x-auto rounded-[24px] border border-white/10 bg-slate-950/40">
            <table className="min-w-full text-left text-sm">
              <thead className="text-xs uppercase tracking-[0.2em] text-muted-foreground">
                <tr>
                  <th className="px-4 pb-3 pt-4">Node</th>
                  <th className="px-4 pb-3 pt-4">Region</th>
                  <th className="px-4 pb-3 pt-4">Status</th>
                  <th className="px-4 pb-3 pt-4">Throughput</th>
                  <th className="px-4 pb-3 pt-4">Latency</th>
                  <th className="px-4 pb-3 pt-4">Incidents</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/10">
                {nodesQuery.data.items.map((node) => (
                  <tr key={node.id} className="cursor-pointer transition hover:bg-white/[0.03]" onClick={() => navigate(`/app/nodes/${node.id}`)}>
                    <td className="px-4 py-4">
                      <div className="font-medium text-white">{node.name}</div>
                      <div className="text-xs text-muted-foreground">{node.site_code}</div>
                    </td>
                    <td className="px-4 py-4 text-slate-300">{node.region}</td>
                    <td className="px-4 py-4"><StatusBadge value={node.status} /></td>
                    <td className="px-4 py-4 text-slate-300">{node.latest_metric ? `${formatCompact(node.latest_metric.throughput_mbps)} Mbps` : "--"}</td>
                    <td className="px-4 py-4 text-slate-300">{node.latest_metric ? `${node.latest_metric.latency_ms.toFixed(1)} ms` : "--"}</td>
                    <td className="px-4 py-4 text-slate-300">{node.open_incidents}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <TableEmptyState title="No nodes matched the current filters" description="Adjust the search term or region filter to widen the registry query." />
        )}
      </Panel>
    </div>
  );
}
