const BASE = import.meta.env.VITE_API_BASE || "/api";

function qs(params = {}) {
  const usp = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v == null || v === "" || v === "ALL") continue;
    usp.append(k, v);
  }
  const s = usp.toString();
  return s ? `?${s}` : "";
}

async function get(path, params) {
  const res = await fetch(`${BASE}${path}${qs(params)}`);
  if (!res.ok) throw new Error(`${path} -> ${res.status}`);
  return res.json();
}

export const api = {
  meta: () => get("/meta"),
  kpis: (f) => get("/kpis", f),
  byZone: (f) => get("/by-zone", f),
  byDay: (f) => get("/by-day", f),
  byHour: (f) => get("/by-hour", f),
  topAlarms: (f, limit = 10) => get("/top-alarms", { ...f, limit }),
  heatmap: (f) => get("/heatmap", f),
  durationBuckets: (f) => get("/duration-buckets", f),
  alarms: (f, page = 1, pageSize = 25) => get("/alarms", { ...f, page, pageSize }),
};
