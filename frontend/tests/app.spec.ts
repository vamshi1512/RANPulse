import { test, expect } from "@playwright/test";

const session = {
  access_token: "playwright-token",
  token_type: "bearer",
  user: {
    id: "user-1",
    email: "admin@ranpulse.dev",
    full_name: "Playwright Admin",
    role: "admin",
    is_active: true,
  },
};

const overview = {
  generated_at: "2026-03-19T14:00:00Z",
  overview_cards: [
    { label: "Network Health", value: "94%", helper: "Composite", tone: "success", change: "+2" },
    { label: "Aggregate Throughput", value: "18.2 Gbps", helper: "Throughput", tone: "info", change: "+1.2" },
    { label: "Average Latency", value: "27.4 ms", helper: "Latency", tone: "warning", change: "-1.0" },
    { label: "Congestion Pressure", value: "68", helper: "Congestion", tone: "warning", change: "2 regions" },
    { label: "Active Sessions", value: "124000", helper: "Sessions", tone: "info", change: "+4k" },
    { label: "Open Incidents", value: "2", helper: "Incidents", tone: "danger", change: "3 actions" },
  ],
  throughput_trend: [
    { timestamp: "2026-03-19T13:00:00Z", value: 14000 },
    { timestamp: "2026-03-19T14:00:00Z", value: 18200 },
  ],
  latency_trend: [
    { timestamp: "2026-03-19T13:00:00Z", value: 22 },
    { timestamp: "2026-03-19T14:00:00Z", value: 27.4 },
  ],
  incident_trend: [{ timestamp: "2026-03-19T14:00:00Z", value: 2 }],
  scaling_trend: [{ timestamp: "2026-03-19T14:00:00Z", value: 3 }],
  region_summary: [
    { region: "eu-north", node_count: 3, health_score: 91, throughput_mbps: 5200, avg_utilization_pct: 72, open_incidents: 1 },
    { region: "us-east", node_count: 3, health_score: 88, throughput_mbps: 4600, avg_utilization_pct: 68, open_incidents: 1 },
  ],
  node_ranking: [
    { id: "node-1", name: "ran-eun1-du-1", region: "eu-north", status: "degraded", throughput_mbps: 3200, latency_ms: 31.2, congestion_score: 82, health_score: 63 },
  ],
  heatmap: [
    { region: "eu-north", node_name: "ran-eun1-du-1", utilization_pct: 82, congestion_score: 82, health_score: 63 },
  ],
  active_incidents: [
    {
      id: "incident-1",
      node_id: "node-1",
      node_name: "ran-eun1-du-1",
      region: "eu-north",
      severity: "critical",
      status: "open",
      incident_type: "congestion",
      title: "Congestion detected on ran-eun1-du-1",
      summary: "Threshold breached",
      metric_name: "congestion_score",
      current_value: 88,
      threshold_value: 74,
      last_seen_at: "2026-03-19T14:00:00Z",
      acknowledged_at: null,
      resolved_at: null,
      acknowledged_by: null,
      notes: [],
    },
  ],
  recent_actions: [
    {
      id: "action-1",
      node_id: "node-1",
      node_name: "ran-eun1-du-1",
      action_type: "scale_up",
      outcome: "success",
      reason: "Utilization crossed threshold",
      previous_capacity: 1,
      new_capacity: 2,
      created_at: "2026-03-19T14:00:00Z",
      details: {},
    },
  ],
  active_scenario: { active_run_id: "run-1", scenario_slug: "metro-evening-peak", phase: "stadium-burst", progress_pct: 54 },
};

const nodes = {
  items: [
    {
      id: "node-1",
      name: "ran-eun1-du-1",
      region: "eu-north",
      environment: "production",
      status: "degraded",
      capacity: 7600,
      priority: "critical",
      vendor: "Ericsson",
      site_code: "STO-DU-01",
      current_scale: 2,
      health_score: 63,
      labels: { cluster: "stockholm" },
      latest_metric: {
        recorded_at: "2026-03-19T14:00:00Z",
        throughput_mbps: 3200,
        latency_ms: 31.2,
        jitter_ms: 3.8,
        packet_loss_pct: 1.6,
        utilization_pct: 82,
        congestion_score: 82,
        active_sessions: 8800,
        scale_status: "scaling_up",
        health_status: "degraded",
        health_score: 63,
        service_health: 61,
      },
      open_incidents: 1,
    },
  ],
  total: 1,
};

const nodeDetail = {
  ...nodes.items[0],
  recent_actions: [{ id: "action-1", action_type: "scale_up", outcome: "success", reason: "Utilization crossed threshold", previous_capacity: 1, new_capacity: 2, created_at: "2026-03-19T14:00:00Z" }],
  recent_incidents: [{ id: "incident-1", title: "Congestion detected on ran-eun1-du-1", severity: "critical", status: "open", last_seen_at: "2026-03-19T14:00:00Z" }],
  metric_history: [
    nodes.items[0].latest_metric,
    { ...nodes.items[0].latest_metric, recorded_at: "2026-03-19T13:50:00Z", throughput_mbps: 2800, latency_ms: 26.1, utilization_pct: 70, congestion_score: 70 },
  ],
};

const incidents = { items: overview.active_incidents, total: 1 };
const scenarios = {
  items: [
    {
      slug: "metro-evening-peak",
      name: "Metro Evening Peak",
      description: "Peak load",
      region_scope: "eu-north",
      duration_seconds: 210,
      deterministic_seed: 23,
      tags: ["peak"],
      timeline: [{ label: "commuter-rush", duration: 75 }],
      traffic_profile: {},
    },
  ],
  total: 1,
};
const runs = {
  items: [{ id: "run-1", scenario_slug: "metro-evening-peak", status: "running", start_tick: 10, elapsed_ticks: 22, baseline_snapshot: {}, comparison: { avg_latency_ms: 29.2, avg_health_score: 88, throughput_gbps: 18.1, control_actions: 3 }, notes: "replay", started_at: "2026-03-19T14:00:00Z", completed_at: null }],
  total: 1,
};
const policy = {
  scale_up_utilization_pct: 78,
  scale_down_utilization_pct: 42,
  latency_threshold_ms: 36,
  packet_loss_threshold_pct: 1.1,
  congestion_threshold: 74,
  unhealthy_health_score: 58,
  min_scale: 1,
  max_scale: 4,
  max_scale_step: 1,
  cooldown_ticks: 3,
  routing_bias: 0.18,
};
const simulation = {
  tick_interval_seconds: 2,
  retention_hours: 12,
  history_seed_points: 72,
  global_noise: 0.12,
  clock_tick: 40,
  active_run_id: "run-1",
  active_scenario_slug: "metro-evening-peak",
};
const users = { items: [session.user], total: 1 };
const audit = { items: [{ id: "audit-1", actor_id: "user-1", actor_email: "admin@ranpulse.dev", action: "policy.update", target_type: "policy", target_id: "default", summary: "Updated scaling thresholds", details: {}, created_at: "2026-03-19T14:00:00Z" }], total: 1 };

async function mockApi(page) {
  await page.route("**/api/v1/**", async (route) => {
    const url = route.request().url();
    const method = route.request().method();
    if (url.endsWith("/auth/login") && method === "POST") return route.fulfill({ json: session });
    if (url.endsWith("/auth/me")) return route.fulfill({ json: session.user });
    if (url.includes("/dashboard/overview")) return route.fulfill({ json: overview });
    if (url.match(/\/nodes\?/)) return route.fulfill({ json: nodes });
    if (url.endsWith("/nodes/node-1")) return route.fulfill({ json: nodeDetail });
    if (url.match(/\/incidents\?/)) return route.fulfill({ json: incidents });
    if (url.endsWith("/incidents/incident-1/acknowledge")) return route.fulfill({ json: { ...overview.active_incidents[0], status: "acknowledged" } });
    if (url.endsWith("/incidents/incident-1/notes")) return route.fulfill({ json: overview.active_incidents[0] });
    if (url.endsWith("/policies") && method === "GET") return route.fulfill({ json: policy });
    if (url.endsWith("/policies") && method === "PUT") return route.fulfill({ json: { ...policy, congestion_threshold: 72 } });
    if (url.endsWith("/policies/simulation") && method === "GET") return route.fulfill({ json: simulation });
    if (url.endsWith("/policies/simulation") && method === "PUT") return route.fulfill({ json: simulation });
    if (url.endsWith("/scenarios")) return route.fulfill({ json: scenarios });
    if (url.endsWith("/scenarios/runs")) return route.fulfill({ json: runs });
    if (url.endsWith("/scenarios/metro-evening-peak/launch")) return route.fulfill({ json: runs.items[0] });
    if (url.endsWith("/auth/users") && method === "GET") return route.fulfill({ json: users });
    if (url.endsWith("/auth/users") && method === "POST") return route.fulfill({ json: { ...session.user, email: "new.operator@ranpulse.dev" } });
    if (url.endsWith("/admin/audit")) return route.fulfill({ json: audit });
    return route.fulfill({ status: 200, json: {} });
  });
}

async function seedSession(page) {
  await page.addInitScript((value) => {
    window.localStorage.setItem("ranpulse-session", JSON.stringify(value));
  }, session);
}

test("login flow works", async ({ page }) => {
  await mockApi(page);
  await page.goto("/login");
  await page.getByRole("button", { name: "Access Console" }).click();
  await expect(page).toHaveURL(/\/app\/dashboard/);
  await expect(page.getByText("Cloud-native RAN observability")).toBeVisible();
});

test("node detail, policy update, incident acknowledgement, and scenario replay are reachable", async ({ page }) => {
  await mockApi(page);
  await seedSession(page);
  await page.goto("/app/dashboard");
  await page.getByRole("link", { name: "Nodes" }).click();
  await page.getByText("ran-eun1-du-1").click();
  await expect(page.getByText("Traffic History")).toBeVisible();
  await page.getByRole("link", { name: "Policies" }).click();
  await page.getByRole("button", { name: "Save Policy" }).click();
  await page.getByRole("link", { name: "Incidents" }).click();
  await page.getByRole("button", { name: "Acknowledge Incident" }).click();
  await page.getByRole("link", { name: "Scenarios" }).click();
  await page.getByRole("button", { name: /Launch Metro Evening Peak/i }).click();
  await expect(page.getByText("Recent Replays")).toBeVisible();
});
