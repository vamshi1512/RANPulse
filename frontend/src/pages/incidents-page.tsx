import { useState } from "react";

import { useAuth } from "@/auth/auth-provider";
import { ConsoleState, TableEmptyState } from "@/components/console-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusBadge } from "@/components/status-badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import {
  useAcknowledgeIncidentMutation,
  useAddIncidentNoteMutation,
  useIncidentsQuery,
} from "@/hooks/use-ranpulse";
import { formatRelative } from "@/lib/format";

export function IncidentsPage() {
  const { session } = useAuth();
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [severityFilter, setSeverityFilter] = useState("all");
  const [selectedIncidentId, setSelectedIncidentId] = useState<string | null>(null);
  const [note, setNote] = useState("");
  const params = new URLSearchParams();
  if (search) params.set("q", search);
  if (statusFilter !== "all") params.set("status", statusFilter);
  if (severityFilter !== "all") params.set("severity", severityFilter);
  const incidentsQuery = useIncidentsQuery(params);
  const acknowledge = useAcknowledgeIncidentMutation();
  const addNote = useAddIncidentNoteMutation();
  const selected = incidentsQuery.data?.items.find((incident) => incident.id === selectedIncidentId) ?? incidentsQuery.data?.items[0];

  if (incidentsQuery.isError) {
    return (
      <ConsoleState
        tone="error"
        title="Incident queue could not be loaded"
        description="The console could not fetch the active incident list or note history."
        actionLabel="Retry Incidents"
        onAction={() => void incidentsQuery.refetch()}
      />
    );
  }

  return (
    <div className="grid gap-4">
      <PageHeader
        eyebrow="Alerting and Incidents"
        title="Congestion, loss, latency, and health events with acknowledgment and note workflows."
        description="Operators can inspect seeded incident state, acknowledge active issues, and capture notes against the event timeline."
      />
      <div className="grid gap-4 xl:grid-cols-[0.8fr_1.2fr]">
        <Panel title="Incident Queue" description="Search and select active or historical events.">
          <div className="grid gap-3 md:grid-cols-3">
            <Input placeholder="Search by title, region, or summary" value={search} onChange={(event) => setSearch(event.target.value)} />
            <Select value={statusFilter} onValueChange={setStatusFilter}>
              <SelectTrigger>
                <SelectValue placeholder="Filter by status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All statuses</SelectItem>
                <SelectItem value="open">Open</SelectItem>
                <SelectItem value="acknowledged">Acknowledged</SelectItem>
                <SelectItem value="resolved">Resolved</SelectItem>
              </SelectContent>
            </Select>
            <Select value={severityFilter} onValueChange={setSeverityFilter}>
              <SelectTrigger>
                <SelectValue placeholder="Filter by severity" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All severities</SelectItem>
                <SelectItem value="critical">Critical</SelectItem>
                <SelectItem value="high">High</SelectItem>
                <SelectItem value="warning">Warning</SelectItem>
              </SelectContent>
            </Select>
          </div>
          {incidentsQuery.isPending ? (
            <ConsoleState
              tone="loading"
              title="Loading incident queue"
              description="Collecting alert posture, acknowledgements, and operator note history."
              className="mt-4 min-h-[320px]"
            />
          ) : incidentsQuery.data?.items.length ? (
            <div className="mt-4 grid gap-3">
              {incidentsQuery.data.items.map((incident) => (
                <button
                  key={incident.id}
                  type="button"
                  onClick={() => setSelectedIncidentId(incident.id)}
                  className={`rounded-[22px] border p-4 text-left transition ${selected?.id === incident.id ? "border-primary/30 bg-primary/10" : "border-white/10 bg-white/[0.04] hover:bg-white/[0.07]"}`}
                >
                  <div className="flex flex-wrap items-center gap-2">
                    <StatusBadge value={incident.severity} />
                    <StatusBadge value={incident.status} />
                  </div>
                  <div className="mt-3 font-medium text-white">{incident.title}</div>
                  <div className="mt-2 text-sm text-muted-foreground">{incident.region}</div>
                  <div className="mt-2 text-xs uppercase tracking-[0.18em] text-muted-foreground">{formatRelative(incident.last_seen_at)}</div>
                </button>
              ))}
            </div>
          ) : (
            <div className="mt-4">
              <TableEmptyState title="No incidents matched the current filters" description="Widen the search or severity filters to inspect more of the incident history." />
            </div>
          )}
        </Panel>

        <Panel title={selected?.title ?? "Incident Detail"} description={selected?.summary ?? "Select an incident to inspect current notes and state."}>
          {selected ? (
            <div className="grid gap-5">
              <div className="flex flex-wrap items-center gap-2">
                <StatusBadge value={selected.severity} />
                <StatusBadge value={selected.status} />
                {selected.node_name ? <StatusBadge value={selected.node_name} className="capitalize" /> : null}
              </div>
              <div className="grid gap-3 md:grid-cols-3">
                <InfoBlock label="Metric" value={selected.metric_name} />
                <InfoBlock label="Current" value={selected.current_value?.toFixed(2) ?? "--"} />
                <InfoBlock label="Threshold" value={selected.threshold_value?.toFixed(2) ?? "--"} />
              </div>

              {session?.user.role !== "observer" ? (
                <div className="grid gap-3">
                  <Textarea
                    placeholder="Add an acknowledgment note or operator context"
                    value={note}
                    onChange={(event) => setNote(event.target.value)}
                  />
                  <div className="flex flex-wrap gap-3">
                    <Button
                      onClick={() => acknowledge.mutate({ incidentId: selected.id, note })}
                      disabled={acknowledge.isPending}
                    >
                      Acknowledge Incident
                    </Button>
                    <Button
                      variant="outline"
                      className="border-white/15 bg-white/5"
                      onClick={() => addNote.mutate({ incidentId: selected.id, content: note })}
                      disabled={!note || addNote.isPending}
                    >
                      Add Note
                    </Button>
                  </div>
                  {acknowledge.error ? <div className="text-sm text-danger">{acknowledge.error.message}</div> : null}
                  {addNote.error ? <div className="text-sm text-danger">{addNote.error.message}</div> : null}
                </div>
              ) : null}

              {selected.notes.length ? (
                <div className="grid gap-3">
                  {selected.notes.map((item) => (
                    <div key={item.id} className="rounded-[22px] border border-white/10 bg-white/[0.04] p-4">
                      <div className="text-sm font-medium text-white">{item.author.full_name}</div>
                      <div className="mt-2 text-sm text-muted-foreground">{item.content}</div>
                      <div className="mt-3 text-xs uppercase tracking-[0.18em] text-muted-foreground">{formatRelative(item.created_at)}</div>
                    </div>
                  ))}
                </div>
              ) : (
                <TableEmptyState title="No operator notes yet" description="Acknowledgement context and incident notes will appear here once operators start triage." />
              )}
            </div>
          ) : (
            <TableEmptyState title="Select an incident" description="Choose an event from the queue to inspect thresholds, notes, and current operator state." />
          )}
        </Panel>
      </div>
    </div>
  );
}

function InfoBlock({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.04] p-4">
      <div className="text-xs uppercase tracking-[0.18em] text-muted-foreground">{label}</div>
      <div className="mt-2 font-display text-2xl text-white">{value}</div>
    </div>
  );
}
