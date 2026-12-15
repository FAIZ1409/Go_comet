const API_BASE = `${import.meta.env.VITE_API_URL || "http://localhost:8000"}/api/v1`;

export interface Shipment {
  id: number;
  tracking_number: string;
  origin_port: string;
  destination_port: string;
  carrier: string;
  status: string;
  eta_days: number;
  created_at: string;
}

export interface AsyncJob {
  id: number;
  task_id: string;
  job_type: string;
  status: string;
  result: string | null;
  created_at: string;
}

export interface RouteResult {
  ports: string[];
  total_transit_days: number | null;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  listShipments: () => request<Shipment[]>("/shipments/"),
  createShipment: (data: {
    tracking_number: string;
    origin_port: string;
    destination_port: string;
    carrier: string;
    eta_days: number;
  }) => request<Shipment>("/shipments/", { method: "POST", body: JSON.stringify(data) }),
  recalculateEta: (id: number) =>
    request<AsyncJob>(`/jobs/recalculate-eta/${id}`, { method: "POST" }),
  triggerReport: () => request<AsyncJob>("/jobs/visibility-report", { method: "POST" }),
  listJobs: () => request<AsyncJob[]>("/jobs/"),
  seedRoutes: () => request<{ lanes_seeded: number }>("/routes/seed", { method: "POST" }),
  findShortestRoute: (origin: string, destination: string) =>
    request<RouteResult>(`/routes/shortest?origin=${origin}&destination=${destination}`),
};
