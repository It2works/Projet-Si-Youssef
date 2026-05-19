import React, { useEffect, useMemo, useState } from "react";
import { api } from "./api.js";
import Header from "./components/Header.jsx";
import Filters from "./components/Filters.jsx";
import KpiCards from "./components/KpiCards.jsx";
import ZoneChart from "./components/ZoneChart.jsx";
import DailyTrend from "./components/DailyTrend.jsx";
import HourlyDistribution from "./components/HourlyDistribution.jsx";
import TopAlarms from "./components/TopAlarms.jsx";
import Heatmap from "./components/Heatmap.jsx";
import DurationChart from "./components/DurationChart.jsx";
import StateBreakdown from "./components/StateBreakdown.jsx";
import AlarmsTable from "./components/AlarmsTable.jsx";

const DEFAULT_FILTERS = { from: "", to: "", zone: "ALL", state: "ALL", search: "" };

export default function App() {
  const [meta, setMeta] = useState(null);
  const [filters, setFilters] = useState(DEFAULT_FILTERS);
  const [kpis, setKpis] = useState(null);
  const [byZone, setByZone] = useState([]);
  const [byDay, setByDay] = useState([]);
  const [byHour, setByHour] = useState([]);
  const [top, setTop] = useState([]);
  const [heat, setHeat] = useState(Array.from({ length: 7 }, () => Array(24).fill(0)));
  const [buckets, setBuckets] = useState([]);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(25);
  const [table, setTable] = useState({ items: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.meta().then(setMeta).catch((e) => setError(String(e)));
  }, []);

  const fkey = useMemo(() => JSON.stringify(filters), [filters]);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    setError(null);
    Promise.all([
      api.kpis(filters),
      api.byZone(filters),
      api.byDay(filters),
      api.byHour(filters),
      api.topAlarms(filters, 10),
      api.heatmap(filters),
      api.durationBuckets(filters),
    ])
      .then(([k, z, d, h, t, hm, b]) => {
        if (!alive) return;
        setKpis(k);
        setByZone(z);
        setByDay(d);
        setByHour(h);
        setTop(t);
        setHeat(hm);
        setBuckets(b);
      })
      .catch((e) => alive && setError(String(e)))
      .finally(() => alive && setLoading(false));
    return () => { alive = false; };
  }, [fkey]);

  useEffect(() => { setPage(1); }, [fkey]);

  useEffect(() => {
    let alive = true;
    api.alarms(filters, page, pageSize).then((r) => alive && setTable(r));
    return () => { alive = false; };
  }, [fkey, page, pageSize]);

  return (
    <div className="app">
      <Header meta={meta} />
      <main className="content">
        <Filters
          meta={meta}
          value={filters}
          onChange={setFilters}
          onReset={() => setFilters(DEFAULT_FILTERS)}
        />

        {error && (
          <div className="card" style={{ marginTop: 16, borderColor: "var(--bad)" }}>
            <h3>Impossible de charger les données</h3>
            <div className="card-sub">{error}</div>
          </div>
        )}

        <div className="section-title">Indicateurs clés</div>
        <KpiCards kpis={kpis} />

        <div className="section-title">Vue d'ensemble</div>
        <div className="grid-2">
          <DailyTrend data={byDay} />
          <ZoneChart data={byZone} />
        </div>

        <div className="section-title">Patterns temporels</div>
        <div className="grid-2">
          <HourlyDistribution data={byHour} />
          <Heatmap grid={heat} />
        </div>

        <div className="section-title">Criticité & priorisation</div>
        <div className="grid-3">
          <TopAlarms data={top} />
          <DurationChart data={buckets} />
          <StateBreakdown kpis={kpis} />
        </div>

        <div className="section-title">Journal détaillé</div>
        <AlarmsTable
          data={table.items}
          page={page}
          pageSize={pageSize}
          total={table.total}
          onPage={setPage}
        />

        {loading && <div className="loading" style={{ marginTop: 18 }}>Chargement…</div>}
      </main>
    </div>
  );
}
