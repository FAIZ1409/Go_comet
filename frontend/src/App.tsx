import { useEffect, useState } from "react";
import { api, AsyncJob, RouteResult, Shipment } from "./api/client";

export default function App() {
  const [shipments, setShipments] = useState<Shipment[]>([]);
  const [jobs, setJobs] = useState<AsyncJob[]>([]);
  const [routeResult, setRouteResult] = useState<RouteResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [form, setForm] = useState({
    tracking_number: "",
    origin_port: "INNSA",
    destination_port: "NLRTM",
    carrier: "Maersk",
    eta_days: 14,
  });

  const [routeQuery, setRouteQuery] = useState({ origin: "INNSA", destination: "DEHAM" });

  const refreshAll = async () => {
    try {
      const [s, j] = await Promise.all([api.listShipments(), api.listJobs()]);
      setShipments(s);
      setJobs(j);
      setError(null);
    } catch (e) {
      setError((e as Error).message);
    }
  };

  useEffect(() => {
    refreshAll();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.createShipment(form);
      setForm({ ...form, tracking_number: "" });
      await refreshAll();
    } catch (e) {
      setError((e as Error).message);
    }
  };

  const handleRouteSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await api.findShortestRoute(routeQuery.origin, routeQuery.destination);
      setRouteResult(res);
      setError(null);
    } catch (e) {
      setError((e as Error).message);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-6 md:p-10">
      <div className="max-w-6xl mx-auto space-y-8">
        <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 border-b border-slate-800 pb-6">
          <div>
            <h1 className="text-3xl font-bold tracking-tight text-indigo-400">
              GoComet Visibility Platform
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              FastAPI + PostgreSQL + Neo4j Graph + Celery/Redis + React
            </p>
          </div>
          <div className="flex gap-3">
            <button
              onClick={() => api.seedRoutes().then(refreshAll).catch((e) => setError(e.message))}
              className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-sm font-medium"
            >
              Seed Neo4j Lanes
            </button>
            <button
              onClick={() => api.triggerReport().then(refreshAll).catch((e) => setError(e.message))}
              className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-sm font-medium"
            >
              Run Visibility Report
            </button>
          </div>
        </header>

        {error && (
          <div className="p-4 rounded-lg bg-red-950/60 border border-red-800 text-red-200 text-sm">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <form
            onSubmit={handleCreate}
            className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4"
          >
            <h2 className="text-lg font-semibold">Create Shipment</h2>
            <input
              required
              placeholder="Tracking # (e.g. GC-2026-001)"
              value={form.tracking_number}
              onChange={(e) => setForm({ ...form, tracking_number: e.target.value })}
              className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-sm"
            />
            <div className="grid grid-cols-2 gap-3">
              <input
                required
                placeholder="Origin (INNSA)"
                value={form.origin_port}
                onChange={(e) => setForm({ ...form, origin_port: e.target.value })}
                className="px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-sm"
              />
              <input
                required
                placeholder="Dest (NLRTM)"
                value={form.destination_port}
                onChange={(e) => setForm({ ...form, destination_port: e.target.value })}
                className="px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-sm"
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <input
                required
                placeholder="Carrier"
                value={form.carrier}
                onChange={(e) => setForm({ ...form, carrier: e.target.value })}
                className="px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-sm"
              />
              <input
                type="number"
                min={1}
                value={form.eta_days}
                onChange={(e) => setForm({ ...form, eta_days: Number(e.target.value) })}
                className="px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-sm"
              />
            </div>
            <button
              type="submit"
              className="w-full py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-sm font-medium"
            >
              Add Shipment
            </button>
          </form>

          <form
            onSubmit={handleRouteSearch}
            className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4 lg:col-span-2"
          >
            <h2 className="text-lg font-semibold">Neo4j Optimal Route Finder</h2>
            <div className="flex flex-col sm:flex-row gap-3">
              <input
                placeholder="Origin Port (INNSA)"
                value={routeQuery.origin}
                onChange={(e) => setRouteQuery({ ...routeQuery, origin: e.target.value })}
                className="flex-1 px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-sm"
              />
              <input
                placeholder="Destination Port (DEHAM)"
                value={routeQuery.destination}
                onChange={(e) => setRouteQuery({ ...routeQuery, destination: e.target.value })}
                className="flex-1 px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-sm"
              />
              <button
                type="submit"
                className="px-5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-sm font-medium"
              >
                Find Route
              </button>
            </div>
            {routeResult && (
              <div className="p-4 rounded-lg bg-slate-950 border border-slate-800 text-sm">
                <p className="text-emerald-400 font-medium">
                  Path: {routeResult.ports.join(" -> ")}
                </p>
                <p className="text-slate-400 mt-1">
                  Estimated Transit: {routeResult.total_transit_days} days
                </p>
              </div>
            )}
          </form>
        </div>

        <section className="bg-slate-900 border border-slate-800 rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold">Active Shipments ({shipments.length})</h2>
            <button onClick={refreshAll} className="text-xs text-indigo-400 hover:underline">
              Refresh
            </button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2 pr-4">Tracking #</th>
                  <th className="py-2 pr-4">Route</th>
                  <th className="py-2 pr-4">Carrier</th>
                  <th className="py-2 pr-4">Status</th>
                  <th className="py-2 pr-4">ETA</th>
                  <th className="py-2">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {shipments.map((s) => (
                  <tr key={s.id}>
                    <td className="py-3 pr-4 font-medium">{s.tracking_number}</td>
                    <td className="py-3 pr-4">
                      {s.origin_port} → {s.destination_port}
                    </td>
                    <td className="py-3 pr-4">{s.carrier}</td>
                    <td className="py-3 pr-4">
                      <span className="px-2 py-0.5 rounded bg-slate-800 text-xs">{s.status}</span>
                    </td>
                    <td className="py-3 pr-4">{s.eta_days}d</td>
                    <td className="py-3">
                      <button
                        onClick={() =>
                          api.recalculateEta(s.id).then(refreshAll).catch((e) => setError(e.message))
                        }
                        className="text-xs text-indigo-400 hover:underline"
                      >
                        Recalculate ETA
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="bg-slate-900 border border-slate-800 rounded-xl p-5">
          <h2 className="text-lg font-semibold mb-4">Celery Async Jobs ({jobs.length})</h2>
          <div className="space-y-2 text-sm">
            {jobs.map((j) => (
              <div
                key={j.id}
                className="flex flex-col sm:flex-row sm:items-center justify-between p-3 rounded-lg bg-slate-950 border border-slate-800"
              >
                <div>
                  <span className="font-medium text-indigo-300">{j.job_type}</span>
                  <span className="text-slate-500 ml-2 text-xs">{j.task_id}</span>
                  {j.result && <p className="text-slate-400 text-xs mt-1">{j.result}</p>}
                </div>
                <span className="px-2 py-0.5 rounded bg-slate-800 text-xs w-fit mt-2 sm:mt-0">
                  {j.status}
                </span>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
