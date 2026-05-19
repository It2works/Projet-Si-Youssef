import React from "react";

export default function Filters({ meta, value, onChange, onReset }) {
  const zones = meta?.zones || {};
  const states = meta?.states || {};
  const set = (k) => (e) => onChange({ ...value, [k]: e.target.value });
  return (
    <div className="filters">
      <label>
        Du
        <input
          type="date"
          value={value.from || ""}
          min={meta?.minDate || undefined}
          max={meta?.maxDate || undefined}
          onChange={set("from")}
        />
      </label>
      <label>
        Au
        <input
          type="date"
          value={value.to || ""}
          min={meta?.minDate || undefined}
          max={meta?.maxDate || undefined}
          onChange={set("to")}
        />
      </label>
      <label>
        Zone
        <select value={value.zone || "ALL"} onChange={set("zone")}>
          <option value="ALL">Toutes les zones</option>
          {Object.entries(zones).map(([code, label]) => (
            <option key={code} value={code}>
              {code} — {label}
            </option>
          ))}
        </select>
      </label>
      <label>
        État
        <select value={value.state || "ALL"} onChange={set("state")}>
          <option value="ALL">Tous</option>
          {Object.entries(states).map(([code, label]) => (
            <option key={code} value={code}>
              {label}
            </option>
          ))}
        </select>
      </label>
      <label>
        Recherche
        <input
          type="text"
          placeholder="ex: pompe, silo, électrode…"
          value={value.search || ""}
          onChange={set("search")}
        />
      </label>
      <button className="btn ghost" onClick={onReset}>
        Réinitialiser
      </button>
    </div>
  );
}
