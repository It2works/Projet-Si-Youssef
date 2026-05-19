import React from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid,
} from "recharts";

export default function DurationChart({ data }) {
  return (
    <div className="card">
      <h3>Durée des indisponibilités</h3>
      <div className="card-sub">Distribution des durées d'alarmes clôturées</div>
      <div style={{ width: "100%", height: 260 }}>
        <ResponsiveContainer>
          <BarChart data={data} layout="vertical" margin={{ top: 6, right: 20, bottom: 0, left: 20 }}>
            <CartesianGrid stroke="#2b3344" strokeDasharray="3 3" />
            <XAxis type="number" stroke="#9aa3b2" fontSize={12} />
            <YAxis dataKey="label" type="category" stroke="#9aa3b2" fontSize={12} width={100} />
            <Tooltip
              contentStyle={{ background: "#1c212c", border: "1px solid #2b3344", borderRadius: 8, fontSize: 12 }}
            />
            <Bar dataKey="count" name="Occurrences" fill="#3b82f6" radius={[0, 8, 8, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
