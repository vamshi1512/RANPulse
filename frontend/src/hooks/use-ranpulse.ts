import { startTransition, useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { useAuth } from "@/auth/auth-provider";
import { api } from "@/lib/api";
import type {
  CreateUserPayload,
  DashboardOverview,
  LaunchScenarioPayload,
  PolicyUpdatePayload,
  SimulationUpdatePayload,
} from "@/types/api";

export function useOverviewQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["overview"],
    enabled: Boolean(session?.access_token),
    queryFn: () => api.overview(session!.access_token),
  });
}

export function useLiveOverview(initialOverview?: DashboardOverview) {
  const { session } = useAuth();
  const [overview, setOverview] = useState<DashboardOverview | undefined>(undefined);
  const [connectionState, setConnectionState] = useState<"connecting" | "streaming" | "snapshot">("snapshot");

  useEffect(() => {
    if (!session?.access_token || navigator.webdriver) {
      return;
    }
    const socket = api.liveWebsocket(session.access_token);
    socket.onopen = () => setConnectionState("streaming");
    socket.onmessage = (event) => {
      const next = JSON.parse(event.data) as DashboardOverview;
      startTransition(() => setOverview(next));
    };
    socket.onerror = () => setConnectionState("snapshot");
    socket.onclose = () => setConnectionState("snapshot");
    return () => socket.close();
  }, [session?.access_token]);

  return {
    overview: overview ?? initialOverview,
    connectionState:
      session?.access_token && !navigator.webdriver
        ? connectionState === "snapshot"
          ? "connecting"
          : connectionState
        : "snapshot",
  };
}

export function useNodesQuery(params: URLSearchParams) {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["nodes", params.toString()],
    enabled: Boolean(session?.access_token),
    queryFn: () => api.nodes(session!.access_token, params),
  });
}

export function useNodeQuery(nodeId: string | undefined) {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["node", nodeId],
    enabled: Boolean(session?.access_token && nodeId),
    queryFn: () => api.node(session!.access_token, nodeId!),
  });
}

export function useIncidentsQuery(params: URLSearchParams) {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["incidents", params.toString()],
    enabled: Boolean(session?.access_token),
    queryFn: () => api.incidents(session!.access_token, params),
  });
}

export function usePolicyQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["policy"],
    enabled: Boolean(session?.access_token),
    queryFn: () => api.policy(session!.access_token),
  });
}

export function useSimulationQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["simulation"],
    enabled: Boolean(session?.access_token),
    queryFn: () => api.simulation(session!.access_token),
  });
}

export function useScenarioTemplatesQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["scenario-templates"],
    enabled: Boolean(session?.access_token),
    queryFn: () => api.scenarioTemplates(session!.access_token),
  });
}

export function useScenarioRunsQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["scenario-runs"],
    enabled: Boolean(session?.access_token),
    queryFn: () => api.scenarioRuns(session!.access_token),
    refetchInterval: 10_000,
  });
}

export function useUsersQuery(enabled = true) {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["users"],
    enabled: Boolean(session?.access_token && enabled),
    queryFn: () => api.users(session!.access_token),
  });
}

export function useAuditQuery(enabled = true) {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["audit"],
    enabled: Boolean(session?.access_token && enabled),
    queryFn: () => api.audit(session!.access_token),
  });
}

function invalidateConsole(queryClient: ReturnType<typeof useQueryClient>) {
  queryClient.invalidateQueries({ queryKey: ["overview"] });
  queryClient.invalidateQueries({ queryKey: ["nodes"] });
  queryClient.invalidateQueries({ queryKey: ["node"] });
  queryClient.invalidateQueries({ queryKey: ["incidents"] });
  queryClient.invalidateQueries({ queryKey: ["scenario-runs"] });
  queryClient.invalidateQueries({ queryKey: ["audit"] });
}

export function useAcknowledgeIncidentMutation() {
  const { session } = useAuth();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ incidentId, note }: { incidentId: string; note: string }) =>
      api.acknowledgeIncident(session!.access_token, incidentId, note),
    onSuccess: () => invalidateConsole(queryClient),
  });
}

export function useAddIncidentNoteMutation() {
  const { session } = useAuth();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ incidentId, content }: { incidentId: string; content: string }) =>
      api.addIncidentNote(session!.access_token, incidentId, content),
    onSuccess: () => invalidateConsole(queryClient),
  });
}

export function useUpdatePolicyMutation() {
  const { session } = useAuth();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: PolicyUpdatePayload) => api.updatePolicy(session!.access_token, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["policy"] });
      invalidateConsole(queryClient);
    },
  });
}

export function useUpdateSimulationMutation() {
  const { session } = useAuth();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: SimulationUpdatePayload) => api.updateSimulation(session!.access_token, payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["simulation"] }),
  });
}

export function useLaunchScenarioMutation() {
  const { session } = useAuth();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: LaunchScenarioPayload) => api.launchScenario(session!.access_token, payload),
    onSuccess: () => invalidateConsole(queryClient),
  });
}

export function useCreateUserMutation() {
  const { session } = useAuth();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: CreateUserPayload) => api.createUser(session!.access_token, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
      queryClient.invalidateQueries({ queryKey: ["audit"] });
    },
  });
}
