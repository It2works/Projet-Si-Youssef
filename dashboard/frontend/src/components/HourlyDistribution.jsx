import React from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, Cell,
} from "recharts";

export default function HourlyDistribution({ data }) {
  const max = Math.max(1, ...data.map((d) => d.count));
  return (
    <div className="card">
      <h3>Distribution horaire</h3>
      <div className="card-sub">Déclenchements ALARME par heure de la journée</div>
      <div style={{ width: "100%", height: 260 }}>
        <ResponsiveContainer>
          <BarChart data={data} margin={{ top: 10, right: 12, bottom: 8, left: -20 }}>
            <CartesianGrid stroke="#2b3344" strokeDasharray="3 3" />
            <XAxis dataKey="hour" stroke="#9aa3b2" fontSize={11} tickFormatter={(h) => `${h}h`} />
            <YAxis stroke="#9aa3b2" fontSize={12} />
            <Tooltip
              contentStyle={{ background: "#1c212c", border: "1px solid #2b3344", borderRadius: 8, fontSize: 12 }}
              labelFormatter={(h) => `${h}h00 — ${h}h59`}
            />
            <Bar dataKey="count" name="ALARME" radius={[6, 6, 0, 0]}>
              {data.map((d, i) => {
                const t = d.count / max;
                const color = `rgb(${214}, ${50 + Math.round(100 * (1 - t))}, ${42 + Math.round(80 * (1 - t))})`;
                return <Cell key={i} fill={color} />;
              })}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
