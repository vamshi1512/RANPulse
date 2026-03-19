import { lazy, Suspense, type ReactNode } from "react";
import { Route, Routes, Navigate } from "react-router-dom";

import { useAuth } from "@/auth/auth-provider";
import { AppShell } from "@/components/app-shell";
import { Skeleton } from "@/components/ui/skeleton";
import { LandingPage } from "@/pages/landing-page";
import { LoginPage } from "@/pages/login-page";

const DashboardPage = lazy(() => import("@/pages/dashboard-page").then((module) => ({ default: module.DashboardPage })));
const NodesPage = lazy(() => import("@/pages/nodes-page").then((module) => ({ default: module.NodesPage })));
const NodeDetailPage = lazy(() => import("@/pages/node-detail-page").then((module) => ({ default: module.NodeDetailPage })));
const IncidentsPage = lazy(() => import("@/pages/incidents-page").then((module) => ({ default: module.IncidentsPage })));
const ScenariosPage = lazy(() => import("@/pages/scenarios-page").then((module) => ({ default: module.ScenariosPage })));
const PoliciesPage = lazy(() => import("@/pages/policies-page").then((module) => ({ default: module.PoliciesPage })));
const AdminPage = lazy(() => import("@/pages/admin-page").then((module) => ({ default: module.AdminPage })));

function RouteFallback() {
  return (
    <div className="grid gap-4">
      <Skeleton className="h-40" />
      <Skeleton className="h-[420px]" />
    </div>
  );
}

function withSuspense(node: ReactNode) {
  return <Suspense fallback={<RouteFallback />}>{node}</Suspense>;
}

export function App() {
  const { hydrated, session } = useAuth();

  if (!hydrated) {
    return (
      <div className="mx-auto flex min-h-screen max-w-5xl items-center justify-center px-6">
        <div className="grid w-full gap-4 md:grid-cols-3">
          <Skeleton className="h-52" />
          <Skeleton className="h-52" />
          <Skeleton className="h-52" />
        </div>
      </div>
    );
  }

  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={session ? <Navigate to="/app/dashboard" replace /> : <LoginPage />} />
      <Route path="/app" element={session ? <AppShell /> : <Navigate to="/login" replace />}>
        <Route index element={withSuspense(<Navigate to="/app/dashboard" replace />)} />
        <Route path="dashboard" element={withSuspense(<DashboardPage />)} />
        <Route path="nodes" element={withSuspense(<NodesPage />)} />
        <Route path="nodes/:nodeId" element={withSuspense(<NodeDetailPage />)} />
        <Route path="incidents" element={withSuspense(<IncidentsPage />)} />
        <Route path="scenarios" element={withSuspense(<ScenariosPage />)} />
        <Route path="policies" element={withSuspense(<PoliciesPage />)} />
        <Route path="admin" element={withSuspense(<AdminPage />)} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
