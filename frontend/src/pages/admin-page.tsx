import { useState } from "react";

import { useAuth } from "@/auth/auth-provider";
import { ConsoleState, TableEmptyState } from "@/components/console-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusBadge } from "@/components/status-badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useAuditQuery, useCreateUserMutation, useUsersQuery } from "@/hooks/use-ranpulse";
import { formatRelative } from "@/lib/format";
import type { CreateUserPayload, UserRole } from "@/types/api";

export function AdminPage() {
  const { session } = useAuth();
  const isAdmin = session?.user.role === "admin";
  const usersQuery = useUsersQuery(isAdmin);
  const auditQuery = useAuditQuery(isAdmin);
  const createUser = useCreateUserMutation();
  const [form, setForm] = useState<CreateUserPayload>({
    email: "new.operator@ranpulse.dev",
    full_name: "New Operator",
    password: "Operator123!",
    role: "operator",
  });

  if (!isAdmin) {
    return (
      <Panel title="Admin Access Required" description="This area is restricted to administrator accounts.">
        <p className="text-sm text-muted-foreground">Use the admin demo credential to view user management and audit history.</p>
      </Panel>
      );
  }

  if (usersQuery.isError || auditQuery.isError) {
    return (
      <ConsoleState
        tone="error"
        title="Admin console could not be loaded"
        description="User management or audit history failed to load for the administrator session."
        actionLabel="Retry Admin Console"
        onAction={() => {
          void usersQuery.refetch();
          void auditQuery.refetch();
        }}
      />
    );
  }

  return (
    <div className="grid gap-4">
      <PageHeader
        eyebrow="Administration"
        title="Manage users, roles, and audit history."
        description="Administrative changes are captured in the audit log and exposed to the operator console for review."
      />
      <div className="grid gap-4 xl:grid-cols-[0.9fr_1.1fr]">
        <Panel title="User Management" description="Create additional admin, operator, or observer accounts.">
          <div className="grid gap-3">
            <Input value={form.email} onChange={(event) => setForm((current) => ({ ...current, email: event.target.value }))} />
            <Input value={form.full_name} onChange={(event) => setForm((current) => ({ ...current, full_name: event.target.value }))} />
            <Input type="password" value={form.password} onChange={(event) => setForm((current) => ({ ...current, password: event.target.value }))} />
            <Select value={form.role} onValueChange={(role) => setForm((current) => ({ ...current, role: role as UserRole }))}>
              <SelectTrigger>
                <SelectValue placeholder="Select role" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="admin">Admin</SelectItem>
                <SelectItem value="operator">Operator</SelectItem>
                <SelectItem value="observer">Observer</SelectItem>
              </SelectContent>
            </Select>
            {createUser.error ? <div className="text-sm text-danger">{createUser.error.message}</div> : null}
            <Button onClick={() => createUser.mutate(form)} disabled={createUser.isPending}>Create User</Button>
          </div>
          <div className="mt-6">
            {usersQuery.isPending ? (
              <ConsoleState
                tone="loading"
                title="Loading users"
                description="Fetching the admin-visible RBAC roster."
                className="min-h-[260px]"
              />
            ) : usersQuery.data?.items.length ? (
              <div className="grid gap-3">
                {usersQuery.data.items.map((user) => (
                  <div key={user.id} className="rounded-[22px] border border-white/10 bg-white/[0.04] p-4">
                    <div className="flex items-center justify-between gap-3">
                      <div>
                        <div className="font-medium text-white">{user.full_name}</div>
                        <div className="text-sm text-muted-foreground">{user.email}</div>
                      </div>
                      <StatusBadge value={user.role} />
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <TableEmptyState title="No users found" description="The current admin session cannot see any registered users." />
            )}
          </div>
        </Panel>

        <Panel title="Audit Log" description="Recent control changes and operator actions.">
          {auditQuery.isPending ? (
            <ConsoleState
              tone="loading"
              title="Loading audit history"
              description="Collecting administrative and operator changes from the audit trail."
              className="min-h-[260px]"
            />
          ) : auditQuery.data?.items.length ? (
            <div className="grid gap-3">
              {auditQuery.data.items.map((entry) => (
                <div key={entry.id} className="rounded-[22px] border border-white/10 bg-white/[0.04] p-4">
                  <div className="flex items-center justify-between gap-3">
                    <div className="font-medium text-white">{entry.summary}</div>
                    <div className="text-xs uppercase tracking-[0.18em] text-muted-foreground">{entry.action}</div>
                  </div>
                  <div className="mt-2 text-sm text-muted-foreground">
                    {entry.actor_email} • {entry.target_type}:{entry.target_id}
                  </div>
                  <div className="mt-2 text-xs uppercase tracking-[0.18em] text-muted-foreground">{formatRelative(entry.created_at)}</div>
                </div>
              ))}
            </div>
          ) : (
            <TableEmptyState title="No audit entries yet" description="Administrative and operator actions will be recorded here as soon as the console is used." />
          )}
        </Panel>
      </div>
    </div>
  );
}
