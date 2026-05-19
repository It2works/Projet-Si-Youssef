import React from "react";

function badgeClass(state) {
  if (state === "+") return "badge s-plus";
  if (state === "-") return "badge s-minus";
  return "badge";
}

function fmtDur(sec) {
  if (!sec) return "—";
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const s = sec % 60;
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

export default function AlarmsTable({ data, page, pageSize, total, onPage }) {
  const lastPage = Math.max(1, Math.ceil(total / pageSize));
  return (
    <div className="card">
      <h3>Journal des alarmes</h3>
      <div className="card-sub">{total.toLocaleString()} événement(s) — page {page} / {lastPage}</div>
      <div className="table-wrap">
        <table className="alarms">
          <thead>
            <tr>
              <th>État</th>
              <th>Date</th>
              <th>Heure</th>
              <th>Durée</th>
              <th>Zone</th>
              <th>Code</th>
              <th className="msg">Description</th>
            </tr>
          </thead>
          <tbody>
            {data.map((r) => (
              <tr key={r.id}>
                <td><span className={badgeClass(r.state)}>{r.stateLabel}</span></td>
                <td>{r.date}</td>
                <td>{r.time || "—"}</td>
                <td>{fmtDur(r.durationSec)}</td>
                <td><span className="zone-chip" title={r.zoneLabel}>{r.zone}</span></td>
                <td>{r.code ?? "—"}</td>
                <td className="msg">{r.message}</td>
              </tr>
            ))}
            {data.length === 0 && (
              <tr><td colSpan={7} style={{ textAlign: "center", color: "var(--text-dim)", padding: 24 }}>
                Aucun événement pour ces filtres.
              </td></tr>
            )}
          </tbody>
        </table>
      </div>
      <div className="pager">
        <div>Affichage {data.length ? (page - 1) * pageSize + 1 : 0} – {(page - 1) * pageSize + data.length} sur {total}</div>
        <div className="ctrls">
          <button disabled={page <= 1} onClick={() => onPage(1)}>«</button>
          <button disabled={page <= 1} onClick={() => onPage(page - 1)}>‹ Préc.</button>
          <button disabled={page >= lastPage} onClick={() => onPage(page + 1)}>Suiv. ›</button>
          <button disabled={page >= lastPage} onClick={() => onPage(lastPage)}>»</button>
        </div>
      </div>
    </div>
  );
}
