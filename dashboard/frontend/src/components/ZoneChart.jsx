import React from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, Legend,
} from "recharts";

export default function ZoneChart({ data }) {
  return (
    <div className="card tall">
      <h3>Événements par zone</h3>
      <div className="card-sub">Répartition ALARME / NORMAL par localisation du four</div>
      <div style={{ width: "100%", height: 310 }}>
        <ResponsiveContainer>
          <BarChart data={data} margin={{ top: 10, right: 16, bottom: 8, left: -16 }}>
            <CartesianGrid stroke="#2b3344" strokeDasharray="3 3" />
            <XAxis dataKey="zone" stroke="#9aa3b2" fontSize={12} />
            <YAxis stroke="#9aa3b2" fontSize={12} />
            <Tooltip
              contentStyle={{ background: "#1c212c", border: "1px solid #2b3344", borderRadius: 8, fontSize: 12 }}
              labelFormatter={(z) => {
                const item = data.find((d) => d.zone === z);
                return `${z} — ${item?.label || ""}`;
              }}
            />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Bar dataKey="alarme" stackId="a" name="ALARME" fill="#ef4444" />
            <Bar dataKey="normal" stackId="a" name="NORMAL" fill="#22c55e" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
