import React from "react";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from "recharts";

const COLORS = {
  ALARME: "#ef4444",
  NORMAL: "#22c55e",
};

export default function StateBreakdown({ kpis }) {
  if (!kpis) return null;
  const data = [
    { name: "ALARME", value: kpis.alarmes },
    { name: "NORMAL", value: kpis.normaux },
  ].filter((d) => d.value > 0);
  return (
    <div className="card">
      <h3>Répartition des événements</h3>
      <div className="card-sub">Plant disturbed vs. plant restored</div>
      <div style={{ width: "100%", height: 260 }}>
        <ResponsiveContainer>
          <PieChart>
            <Pie
              data={data}
              dataKey="value"
              nameKey="name"
              innerRadius={55}
              outerRadius={95}
              paddingAngle={3}
              stroke="#1c212c"
            >
              {data.map((d) => (
                <Cell key={d.name} fill={COLORS[d.name] || "#888"} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{ background: "#1c212c", border: "1px solid #2b3344", borderRadius: 8, fontSize: 12 }}
            />
            <Legend wrapperStyle={{ fontSize: 12 }} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
