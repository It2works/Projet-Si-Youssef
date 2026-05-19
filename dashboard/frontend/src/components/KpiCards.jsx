import React from "react";

function Card({ label, value, sub, icon, color = "var(--primary)" }) {
  return (
    <div className="kpi" style={{ "--accent-color": color }}>
      <div className="icon" aria-hidden>{icon}</div>
      <div className="label">{label}</div>
      <div className="value">{value}</div>
      {sub && <div className="sub">{sub}</div>}
    </div>
  );
}

export default function KpiCards({ kpis }) {
  if (!kpis) return null;
  return (
    <div className="kpi-grid">
      <Card
        label="Total événements"
        value={kpis.totalEvents.toLocaleString()}
        sub={`${kpis.distinctDays} jours actifs · ${kpis.distinctZones} zones`}
        icon="∑"
      />
      <Card
        label="ALARMES"
        value={kpis.alarmes.toLocaleString()}
        sub={`Moyenne ${kpis.avgAlarmsPerDay} / jour`}
        icon="!"
        color="#ef4444"
      />
      <Card
        label="Retours NORMAL"
        value={kpis.normaux.toLocaleString()}
        sub="Situations clôturées"
        icon="✓"
        color="#22c55e"
      />
      <Card
        label="Alarmes ouvertes"
        value={kpis.openAlarms.toLocaleString()}
        sub={`${kpis.normaux} retours NORMAL`}
        icon="◯"
        color={kpis.openAlarms > 0 ? "#f59e0b" : "#22c55e"}
      />
      <Card
        label="Indisponibilité totale"
        value={kpis.totalDowntime}
        sub={`${(kpis.totalDowntimeSec / 3600).toFixed(1)} h cumulées`}
        icon="⏱"
        color="#3b82f6"
      />
      <Card
        label="Durée moyenne d'arrêt"
        value={kpis.avgDowntime}
        sub="Par alarme clôturée"
        icon="μ"
        color="#22c55e"
      />
      <Card
        label="Arrêt le plus long"
        value={kpis.longestDowntime}
        sub={
          kpis.longestDowntimeMessage
            ? `${kpis.longestDowntimeZone} · ${kpis.longestDowntimeMessage}`
            : "—"
        }
        icon="↑"
        color="#d6322a"
      />
      <Card
        label="Zone la plus critique"
        value={kpis.topZone || "—"}
        sub={
          kpis.topZone
            ? `${kpis.topZoneCount} alarmes · ${kpis.topZoneLabel}`
            : "—"
        }
        icon="◆"
        color="#ef5a52"
      />
    </div>
  );
}
