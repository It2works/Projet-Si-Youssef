import React from "react";
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, Legend,
} from "recharts";

export default function DailyTrend({ data }) {
  return (
    <div className="card tall">
      <h3>Évolution journalière</h3>
      <div className="card-sub">Nombre d'événements ALARME / NORMAL par jour</div>
      <div style={{ width: "100%", height: 310 }}>
        <ResponsiveContainer>
          <AreaChart data={data} margin={{ top: 10, right: 16, bottom: 8, left: -16 }}>
            <defs>
              <linearGradient id="gAl" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#ef4444" stopOpacity={0.55} />
                <stop offset="100%" stopColor="#ef4444" stopOpacity={0.02} />
              </linearGradient>
              <linearGradient id="gNo" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#22c55e" stopOpacity={0.5} />
                <stop offset="100%" stopColor="#22c55e" stopOpacity={0.02} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="#2b3344" strokeDasharray="3 3" />
            <XAxis dataKey="date" stroke="#9aa3b2" fontSize={11} />
            <YAxis stroke="#9aa3b2" fontSize={12} />
            <Tooltip
              contentStyle={{ background: "#1c212c", border: "1px solid #2b3344", borderRadius: 8, fontSize: 12 }}
            />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Area type="monotone" dataKey="alarme" name="ALARME" stroke="#ef4444" fill="url(#gAl)" strokeWidth={2} />
            <Area type="monotone" dataKey="normal" name="NORMAL" stroke="#22c55e" fill="url(#gNo)" strokeWidth={2} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
