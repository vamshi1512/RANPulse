export type UserRole = "admin" | "operator" | "observer";
export type IncidentStatus = "open" | "acknowledged" | "resolved";
export type NodeStatus = "healthy" | "degraded" | "unhealthy" | "offline";
export type NodeEnvironment = "production" | "staging" | "lab";
export type NodePriority = "critical" | "high" | "standard";
export type MetricTone = "success" | "warning" | "danger" | "info";
export type ActionType = "scale_up" | "scale_down" | "rebalance" | "failover" | "policy_update" | "scenario_start";
export type ActionOutcome = "success" | "failed" | "simulated";
export type ScenarioRunStatus = "ready" | "running" | "completed" | "failed";
export type JsonValue = string | number | boolean | null | JsonObject | JsonValue[];
export interface JsonObject {
  [key: string]: JsonValue;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
}

export interface AuthSession {
  access_token: string;
  token_type: string;
  user: User;
}

export interface ListResponse<T> {
  items: T[];
  total: number;
}

export interface TrendPoint {
  timestamp: string;
  value: number;
}

export interface MetricCard {
  label: string;
  value: string;
  helper: string;
  tone: MetricTone;
  change: string;
}

export interface IncidentNote {
  id: string;
  content: string;
  created_at: string;
  author: User;
}

export interface Incident {
  id: string;
  node_id: string | null;
  node_name: string | null;
  region: string;
  severity: string;
  status: IncidentStatus;
  incident_type: string;
  title: string;
  summary: string;
  metric_name: string;
  current_value: number | null;
  threshold_value: number | null;
  last_seen_at: string;
  acknowledged_at: string | null;
  resolved_at: string | null;
  acknowledged_by: User | null;
  notes: IncidentNote[];
}

export interface ControlAction {
  id: string;
  node_id: string | null;
  node_name: string | null;
  action_type: ActionType;
  outcome: ActionOutcome;
  reason: string;
  previous_capacity: number;
  new_capacity: number;
  created_at: string;
  details: JsonObject;
}

export interface MetricSnapshot {
  recorded_at: string;
  throughput_mbps: number;
  latency_ms: number;
  jitter_ms: number;
  packet_loss_pct: number;
  utilization_pct: number;
  congestion_score: number;
  active_sessions: number;
  scale_status: string;
  health_status: NodeStatus;
  health_score: number;
  service_health: number;
}

export interface NodeItem {
  id: string;
  name: string;
  region: string;
  environment: NodeEnvironment;
  status: NodeStatus;
  capacity: number;
  priority: NodePriority;
  vendor: string;
  site_code: string;
  current_scale: number;
  health_score: number;
  labels: Record<string, string>;
  latest_metric: MetricSnapshot | null;
  open_incidents: number;
}

export interface NodeDetail extends NodeItem {
  recent_actions: Array<Pick<ControlAction, "id" | "action_type" | "outcome" | "reason" | "previous_capacity" | "new_capacity" | "created_at">>;
  recent_incidents: Array<{
    id: string;
    title: string;
    severity: string;
    status: IncidentStatus;
    last_seen_at: string;
  }>;
  metric_history: MetricSnapshot[];
}

export interface PolicyConfig {
  scale_up_utilization_pct: number;
  scale_down_utilization_pct: number;
  latency_threshold_ms: number;
  packet_loss_threshold_pct: number;
  congestion_threshold: number;
  unhealthy_health_score: number;
  min_scale: number;
  max_scale: number;
  max_scale_step: number;
  cooldown_ticks: number;
  routing_bias: number;
}

export interface SimulationConfig {
  tick_interval_seconds: number;
  retention_hours: number;
  history_seed_points: number;
  global_noise: number;
  clock_tick: number;
  active_run_id: string | null;
  active_scenario_slug: string | null;
}

export interface ScenarioTemplate {
  slug: string;
  name: string;
  description: string;
  region_scope: string;
  duration_seconds: number;
  deterministic_seed: number;
  tags: string[];
  timeline: ScenarioPhase[];
  traffic_profile: JsonObject;
}

export interface ScenarioPhase {
  label: string;
  start?: number;
  duration: number;
  load?: number;
  latency_boost?: number;
  jitter_boost?: number;
  packet_loss_boost?: number;
  congestion_boost?: number;
  health_penalty?: number;
  region_bias?: Record<string, number>;
  burst_nodes?: string[];
  failure_nodes?: string[];
}

export interface ScenarioRun {
  id: string;
  scenario_slug: string;
  status: ScenarioRunStatus;
  start_tick: number;
  elapsed_ticks: number;
  baseline_snapshot: JsonObject;
  comparison: JsonObject;
  notes: string;
  started_at: string;
  completed_at: string | null;
}

export interface AuditEntry {
  id: string;
  actor_id: string | null;
  actor_email: string;
  action: string;
  target_type: string;
  target_id: string;
  summary: string;
  details: JsonObject;
  created_at: string;
}

export interface DashboardOverview {
  generated_at: string;
  overview_cards: MetricCard[];
  throughput_trend: TrendPoint[];
  latency_trend: TrendPoint[];
  incident_trend: TrendPoint[];
  scaling_trend: TrendPoint[];
  region_summary: Array<{
    region: string;
    node_count: number;
    health_score: number;
    throughput_mbps: number;
    avg_utilization_pct: number;
    open_incidents: number;
  }>;
  node_ranking: Array<{
    id: string;
    name: string;
    region: string;
    status: string;
    throughput_mbps: number;
    latency_ms: number;
    congestion_score: number;
    health_score: number;
  }>;
  heatmap: Array<{
    region: string;
    node_name: string;
    utilization_pct: number;
    congestion_score: number;
    health_score: number;
  }>;
  active_incidents: Incident[];
  recent_actions: ControlAction[];
  active_scenario: {
    active_run_id: string | null;
    scenario_slug: string | null;
    phase: string;
    progress_pct: number;
  };
}

export type PolicyUpdatePayload = PolicyConfig;

export interface SimulationUpdatePayload {
  tick_interval_seconds: number;
  retention_hours: number;
  history_seed_points: number;
  global_noise: number;
}

export interface CreateUserPayload {
  email: string;
  full_name: string;
  password: string;
  role: UserRole;
}

export interface LaunchScenarioPayload {
  slug: string;
  notes: string;
}
