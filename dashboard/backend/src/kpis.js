import { ZONE_LABELS } from "./parseCsv.js";

// Apply date / zone / state filters expressed as plain query-string objects.
export function filterRows(rows, query = {}) {
  const { from, to, zone, state, search } = query;
  const z = (zone || "").toUpperCase();
  const s = (state || "").trim();
  const q = (search || "").toLowerCase();
  return rows.filter((r) => {
    if (from && r.date < from) return false;
    if (to && r.date > to) return false;
    if (z && z !== "ALL" && r.zone !== z) return false;
    if (s && s !== "ALL" && r.state !== s) return false;
    if (q && !r.message.toLowerCase().includes(q) && !r.raw.toLowerCase().includes(q)) return false;
    return true;
  });
}

function fmtDuration(sec) {
  if (!sec || sec < 0) return "00:00:00";
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const s = sec % 60;
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

export function computeKpis(rows) {
  const total = rows.length;
  const alarmes = rows.filter((r) => r.state === "+");
  const normaux = rows.filter((r) => r.state === "-");

  const cleared = normaux.length;
  const open = Math.max(alarmes.length - cleared, 0);

  // Mean downtime per closed alarm — based on NORMAL rows whose duration is non-zero.
  const withDur = normaux.filter((r) => r.durationSec > 0);
  const totalDownSec = withDur.reduce((acc, r) => acc + r.durationSec, 0);
  const avgDownSec = withDur.length ? Math.round(totalDownSec / withDur.length) : 0;
  const maxDown = withDur.reduce((m, r) => (r.durationSec > m.durationSec ? r : m), { durationSec: 0 });

  const zones = new Set(rows.map((r) => r.zone).filter(Boolean));
  const days = new Set(rows.map((r) => r.date));

  const zoneCounts = {};
  for (const r of alarmes) zoneCounts[r.zone] = (zoneCounts[r.zone] || 0) + 1;
  let topZone = null;
  let topZoneCount = 0;
  for (const [k, v] of Object.entries(zoneCounts)) {
    if (v > topZoneCount) {
      topZone = k;
      topZoneCount = v;
    }
  }

  const avgPerDay = days.size ? +(alarmes.length / days.size).toFixed(1) : 0;

  return {
    totalEvents: total,
    alarmes: alarmes.length,
    normaux: cleared,
    openAlarms: open,
    distinctZones: zones.size,
    distinctDays: days.size,
    avgAlarmsPerDay: avgPerDay,
    avgDowntimeSec: avgDownSec,
    avgDowntime: fmtDuration(avgDownSec),
    totalDowntimeSec: totalDownSec,
    totalDowntime: fmtDuration(totalDownSec),
    longestDowntimeSec: maxDown.durationSec || 0,
    longestDowntime: fmtDuration(maxDown.durationSec || 0),
    longestDowntimeMessage: maxDown.message || null,
    longestDowntimeZone: maxDown.zone || null,
    topZone,
    topZoneLabel: topZone ? ZONE_LABELS[topZone] || topZone : null,
    topZoneCount,
  };
}

export function groupByZone(rows) {
  const counts = {};
  for (const r of rows) {
    if (!r.zone) continue;
    if (!counts[r.zone]) counts[r.zone] = { zone: r.zone, label: ZONE_LABELS[r.zone] || r.zone, alarme: 0, normal: 0, total: 0, downtimeSec: 0 };
    counts[r.zone].total++;
    if (r.state === "+") counts[r.zone].alarme++;
    else if (r.state === "-") {
      counts[r.zone].normal++;
      counts[r.zone].downtimeSec += r.durationSec;
    }
  }
  return Object.values(counts).sort((a, b) => b.total - a.total);
}

export function groupByDay(rows) {
  const m = {};
  for (const r of rows) {
    if (!m[r.date]) m[r.date] = { date: r.date, alarme: 0, normal: 0 };
    if (r.state === "+") m[r.date].alarme++;
    else if (r.state === "-") m[r.date].normal++;
  }
  return Object.values(m).sort((a, b) => a.date.localeCompare(b.date));
}

export function groupByHour(rows) {
  const buckets = Array.from({ length: 24 }, (_, h) => ({ hour: h, count: 0 }));
  for (const r of rows) {
    if (r.hour == null) continue;
    if (r.state !== "+") continue;
    buckets[r.hour].count++;
  }
  return buckets;
}

export function topAlarms(rows, n = 10) {
  const m = {};
  for (const r of rows) {
    if (r.state !== "+") continue;
    const key = `${r.zone}::${r.code ?? "-"}::${r.message}`;
    if (!m[key]) m[key] = { zone: r.zone, zoneLabel: ZONE_LABELS[r.zone] || r.zone, code: r.code, message: r.message, count: 0 };
    m[key].count++;
  }
  return Object.values(m).sort((a, b) => b.count - a.count).slice(0, n);
}

export function heatmap(rows) {
  // [weekday(0=Sun..6=Sat)][hour] count of apparitions
  const grid = Array.from({ length: 7 }, () => Array(24).fill(0));
  for (const r of rows) {
    if (r.state !== "+" || r.hour == null) continue;
    const d = new Date(r.timestamp);
    if (Number.isNaN(d.getTime())) continue;
    const dow = d.getDay();
    grid[dow][r.hour]++;
  }
  return grid;
}

export function durationBuckets(rows) {
  // distribution of cleared-alarm durations
  const buckets = [
    { label: "< 1 min", max: 60, count: 0 },
    { label: "1 - 5 min", max: 300, count: 0 },
    { label: "5 - 30 min", max: 1800, count: 0 },
    { label: "30 min - 2 h", max: 7200, count: 0 },
    { label: "2 - 8 h", max: 28800, count: 0 },
    { label: "> 8 h", max: Infinity, count: 0 },
  ];
  for (const r of rows) {
    if (r.state !== "-") continue;
    if (r.durationSec <= 0) continue;
    for (const b of buckets) {
      if (r.durationSec <= b.max) {
        b.count++;
        break;
      }
    }
  }
  return buckets.map(({ label, count }) => ({ label, count }));
}
