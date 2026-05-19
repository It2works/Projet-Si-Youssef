import React from "react";

export default function Header({ meta }) {
  const range =
    meta?.minDate && meta?.maxDate
      ? `${meta.minDate} → ${meta.maxDate}`
      : "—";
  return (
    <header className="header">
      <div className="brand">
        <img src="/logo.png" alt="El Floudah" />
        <div className="title">
          <b>EL FLOUDAH — Supervision Four-Poche</b>
          <span>Tableau de bord alarmes & disponibilité</span>
        </div>
      </div>
      <div className="header-actions">
        <span className="pill">{meta?.totalRows ?? 0} événements</span>
        <span className="pill">Période : {range}</span>
        <span className="pill live">Données chargées</span>
      </div>
    </header>
  );
}
