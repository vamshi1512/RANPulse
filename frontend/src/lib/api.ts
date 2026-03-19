import type {
  AuditEntry,
  AuthSession,
  CreateUserPayload,
  DashboardOverview,
  Incident,
  LaunchScenarioPayload,
  ListResponse,
  NodeDetail,
  NodeItem,
  PolicyConfig,
  PolicyUpdatePayload,
  ScenarioRun,
  ScenarioTemplate,
  SimulationConfig,
  SimulationUpdatePayload,
  User,
} from "@/types/api";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

function isAbsoluteUrl(url: string) {
  return url.startsWith("http://") || url.startsWith("https://");
}

function websocketBase() {
  const configured = import.meta.env.VITE_WS_BASE_URL;
  if (configured) {
    return configured.replace(/\/$/, "");
  }
  const base = isAbsoluteUrl(API_BASE_URL) ? new URL(API_BASE_URL) : new URL(API_BASE_URL, window.location.origin);
  base.protocol = base.protocol === "https:" ? "wss:" : "ws:";
  return base.toString().replace(/\/$/, "");
}

async function request<T>(path: string, init: RequestInit = {}, token?: string): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("Content-Type", "application/json");
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
  });

  if (!response.ok) {
    let message = "Request failed";
    try {
      const body = await response.json();
      message = body.detail ?? body.error?.message ?? message;
    } catch {
      message = response.statusText || message;
    }
    throw new ApiError(message, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export const api = {
  login(email: string, password: string) {
    return request<AuthSession>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  },
  me(token: string) {
    return request<User>("/auth/me", { method: "GET" }, token);
  },
  users(token: string) {
    return request<ListResponse<User>>("/auth/users", { method: "GET" }, token);
  },
  createUser(token: string, payload: CreateUserPayload) {
    return request<User>("/auth/users", { method: "POST", body: JSON.stringify(payload) }, token);
  },
  overview(token: string) {
    return request<DashboardOverview>("/dashboard/overview", { method: "GET" }, token);
  },
  liveWebsocket(token: string) {
    return new WebSocket(`${websocketBase()}/dashboard/stream/live?token=${encodeURIComponent(token)}`);
  },
  nodes(token: string, params: URLSearchParams) {
    return request<ListResponse<NodeItem>>(`/nodes?${params.toString()}`, { method: "GET" }, token);
  },
  node(token: string, nodeId: string) {
    return request<NodeDetail>(`/nodes/${nodeId}`, { method: "GET" }, token);
  },
  incidents(token: string, params: URLSearchParams) {
    return request<ListResponse<Incident>>(`/incidents?${params.toString()}`, { method: "GET" }, token);
  },
  incident(token: string, incidentId: string) {
    return request<Incident>(`/incidents/${incidentId}`, { method: "GET" }, token);
  },
  acknowledgeIncident(token: string, incidentId: string, note: string) {
    return request<Incident>(
      `/incidents/${incidentId}/acknowledge`,
      { method: "POST", body: JSON.stringify({ note }) },
      token,
    );
  },
  addIncidentNote(token: string, incidentId: string, content: string) {
    return request<Incident>(
      `/incidents/${incidentId}/notes`,
      { method: "POST", body: JSON.stringify({ content }) },
      token,
    );
  },
  policy(token: string) {
    return request<PolicyConfig>("/policies", { method: "GET" }, token);
  },
  updatePolicy(token: string, payload: PolicyUpdatePayload) {
    return request<PolicyConfig>("/policies", { method: "PUT", body: JSON.stringify(payload) }, token);
  },
  simulation(token: string) {
    return request<SimulationConfig>("/policies/simulation", { method: "GET" }, token);
  },
  updateSimulation(token: string, payload: SimulationUpdatePayload) {
    return request<SimulationConfig>("/policies/simulation", { method: "PUT", body: JSON.stringify(payload) }, token);
  },
  scenarioTemplates(token: string) {
    return request<ListResponse<ScenarioTemplate>>("/scenarios", { method: "GET" }, token);
  },
  scenarioRuns(token: string) {
    return request<ListResponse<ScenarioRun>>("/scenarios/runs", { method: "GET" }, token);
  },
  launchScenario(token: string, payload: LaunchScenarioPayload) {
    return request<ScenarioRun>(
      `/scenarios/${payload.slug}/launch`,
      { method: "POST", body: JSON.stringify({ notes: payload.notes }) },
      token,
    );
  },
  audit(token: string) {
    return request<ListResponse<AuditEntry>>("/admin/audit", { method: "GET" }, token);
  },
};
