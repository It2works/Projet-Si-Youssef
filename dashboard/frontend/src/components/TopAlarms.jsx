import React from "react";

export default function TopAlarms({ data }) {
  return (
    <div className="card">
      <h3>Top alarmes récurrentes</h3>
      <div className="card-sub">Les défauts qui apparaissent le plus souvent</div>
      <div className="top-list">
        {data.map((row, i) => (
          <div className="top-row" key={i}>
            <div className="rank">#{i + 1}</div>
            <div className="zone-chip" title={row.zoneLabel}>{row.zone}</div>
            <div className="msg" title={row.message}>
              {row.code != null ? <b>[{row.code}] </b> : null}
              {row.message}
            </div>
            <div className="count">{row.count}×</div>
          </div>
        ))}
        {data.length === 0 && (
          <div style={{ color: "var(--text-dim)", fontSize: 13 }}>Aucune donnée pour les filtres actuels.</div>
        )}
      </div>
    </div>
  );
}
