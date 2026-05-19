import React from "react";

const DAYS = ["Dim", "Lun", "Mar", "Mer", "Jeu", "Ven", "Sam"];

export default function Heatmap({ grid }) {
  const max = Math.max(1, ...grid.flat());
  return (
    <div className="card">
      <h3>Carte de chaleur — jour × heure</h3>
      <div className="card-sub">Concentration des événements ALARME ({max} max)</div>
      <div className="heatmap" style={{ marginTop: 8 }}>
        <div className="hh" />
        {Array.from({ length: 24 }, (_, h) => (
          <div className="hh" key={h}>{h}</div>
        ))}
        {grid.map((row, d) => (
          <React.Fragment key={d}>
            <div className="dd">{DAYS[d]}</div>
            {row.map((v, h) => {
              const t = v / max;
              const bg = v === 0
                ? "var(--bg-2)"
                : `rgba(214, 50, 42, ${0.15 + 0.85 * t})`;
              return (
                <div
                  key={h}
                  className="cell"
                  title={`${DAYS[d]} ${h}h — ${v} ALARME`}
                  style={{ background: bg }}
                />
              );
            })}
          </React.Fragment>
        ))}
      </div>
      <div className="legend" style={{ marginTop: 12 }}>
        <span><span className="dot" style={{ background: "var(--bg-2)" }} />0</span>
        <span><span className="dot" style={{ background: "rgba(214,50,42,0.3)" }} />faible</span>
        <span><span className="dot" style={{ background: "rgba(214,50,42,0.6)" }} />moyen</span>
        <span><span className="dot" style={{ background: "rgba(214,50,42,1)" }} />élevé</span>
      </div>
    </div>
  );
}
