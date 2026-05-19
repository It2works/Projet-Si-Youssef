import {
  AlertTriangle,
  Wrench,
  ShieldCheck,
  Sliders,
  Clock,
  Cpu,
  Hash,
} from "lucide-react";
import type { AlarmAnalysis, Priority, Severity } from "../types";

const sevStyles: Record<Severity, { bg: string; text: string; ring: string; label: string }> = {
  critical: {
    bg: "bg-rose-50",
    text: "text-rose-700",
    ring: "ring-rose-200",
    label: "Critical",
  },
  high: {
    bg: "bg-orange-50",
    text: "text-orange-700",
    ring: "ring-orange-200",
    label: "High",
  },
  medium: {
    bg: "bg-amber-50",
    text: "text-amber-700",
    ring: "ring-amber-200",
    label: "Medium",
  },
  low: {
    bg: "bg-emerald-50",
    text: "text-emerald-700",
    ring: "ring-emerald-200",
    label: "Low",
  },
};

const priorityStyles: Record<Priority, string> = {
  immediate: "bg-rose-100 text-rose-700 border-rose-200",
  urgent: "bg-orange-100 text-orange-700 border-orange-200",
  normal: "bg-sky-100 text-sky-700 border-sky-200",
  low: "bg-slate-100 text-slate-600 border-slate-200",
};

export function AnalysisCard({ data }: { data: AlarmAnalysis }) {
  const sev = sevStyles[data.severity] ?? sevStyles.low;

  return (
    <div className="space-y-4 animate-fade-in">
      {/* Hero */}
      <div className="card p-5">
        <div className="flex items-start justify-between gap-4 flex-wrap">
          <div className="flex items-start gap-3">
            <div
              className={`h-11 w-11 rounded-xl ${sev.bg} ${sev.text} ring-1 ${sev.ring} flex items-center justify-center`}
            >
              <AlertTriangle className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2 flex-wrap">
                <h3 className="text-lg font-semibold text-slate-900">
                  {data.system} · {data.location}
                </h3>
                <span
                  className={`chip ${sev.bg} ${sev.text} ring-1 ${sev.ring}`}
                >
                  {sev.label}
                </span>
              </div>
              <p className="text-sm text-slate-600 mt-1 max-w-2xl">
                {data.description}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 text-xs text-slate-500">
            <Meta icon={<Hash className="h-3.5 w-3.5" />} label={data.alarm_id} />
            <Meta
              icon={<Clock className="h-3.5 w-3.5" />}
              label={`${data.processing_time_ms} ms`}
            />
          </div>
        </div>

        {/* Tech details */}
        {data.technical_details && Object.keys(data.technical_details).length > 0 && (
          <div className="mt-4 grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-2">
            {Object.entries(data.technical_details).map(([k, v]) => (
              <div
                key={k}
                className="rounded-lg bg-slate-50 border border-slate-200/70 px-3 py-2"
              >
                <div className="label">{k.replace(/_/g, " ")}</div>
                <div className="mt-0.5 text-sm text-slate-800 font-medium truncate">
                  {String(v ?? "—")}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recommendations */}
      {data.recommendations?.length > 0 && (
        <Section
          title="Recommendations"
          icon={<Sliders className="h-4 w-4" />}
          count={data.recommendations.length}
        >
          <div className="grid md:grid-cols-2 gap-3">
            {data.recommendations.map((r, i) => (
              <div key={i} className="rounded-xl border border-slate-200 p-4 bg-white">
                <div className="flex items-start justify-between gap-2">
                  <h4 className="text-sm font-semibold text-slate-900">
                    {r.title}
                  </h4>
                  <span
                    className={`chip border ${priorityStyles[r.priority]}`}
                  >
                    {r.priority}
                  </span>
                </div>
                <p className="text-sm text-slate-600 mt-1">{r.description}</p>
                <div className="mt-2 flex flex-wrap gap-2">
                  <span className="chip bg-slate-100 text-slate-600">{r.type}</span>
                  {r.estimated_duration && (
                    <span className="chip bg-slate-100 text-slate-600">
                      <Clock className="h-3 w-3" /> {r.estimated_duration}
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* Maintenance */}
      {data.maintenance_actions?.length > 0 && (
        <Section
          title="Maintenance Actions"
          icon={<Wrench className="h-4 w-4" />}
          count={data.maintenance_actions.length}
        >
          <ul className="space-y-2">
            {data.maintenance_actions.map((m, i) => (
              <li
                key={i}
                className="rounded-xl border border-slate-200 px-4 py-3 bg-white"
              >
                <div className="flex items-start justify-between gap-2">
                  <p className="text-sm text-slate-800">{m.action}</p>
                  <span className={`chip border ${priorityStyles[m.priority]}`}>
                    {m.priority}
                  </span>
                </div>
                <div className="mt-2 flex flex-wrap gap-2 text-xs text-slate-500">
                  {m.estimated_time && (
                    <span className="chip bg-slate-100">
                      <Clock className="h-3 w-3" /> {m.estimated_time}
                    </span>
                  )}
                  {m.skill_level && (
                    <span className="chip bg-slate-100">{m.skill_level}</span>
                  )}
                  {m.required_tools?.map((t) => (
                    <span key={t} className="chip bg-slate-100">
                      {t}
                    </span>
                  ))}
                </div>
              </li>
            ))}
          </ul>
        </Section>
      )}

      {/* Safety */}
      {data.safety_procedures?.length > 0 && (
        <Section
          title="Safety Procedures"
          icon={<ShieldCheck className="h-4 w-4" />}
          count={data.safety_procedures.length}
        >
          <div className="grid md:grid-cols-2 gap-3">
            {data.safety_procedures.map((s, i) => (
              <div key={i} className="rounded-xl border border-slate-200 p-4 bg-white">
                <div className="flex items-center gap-2">
                  <span className="chip bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200">
                    {s.procedure_type}
                  </span>
                  {s.required && (
                    <span className="chip bg-rose-50 text-rose-700 ring-1 ring-rose-200">
                      required
                    </span>
                  )}
                </div>
                <p className="text-sm text-slate-700 mt-2">{s.description}</p>
                {s.ppe_required && s.ppe_required.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {s.ppe_required.map((p) => (
                      <span key={p} className="chip bg-slate-100 text-slate-600">
                        {p}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* Operational */}
      {data.operational_adjustments?.length > 0 && (
        <Section
          title="Operational Adjustments"
          icon={<Cpu className="h-4 w-4" />}
          count={data.operational_adjustments.length}
        >
          <ul className="space-y-2">
            {data.operational_adjustments.map((o, i) => (
              <li
                key={i}
                className="rounded-xl border border-slate-200 px-4 py-3 bg-white"
              >
                <p className="text-sm font-medium text-slate-900">
                  {o.adjustment}
                </p>
                <p className="text-sm text-slate-600 mt-1">
                  <span className="text-slate-500">Why: </span>
                  {o.rationale}
                </p>
                <p className="text-sm text-slate-600">
                  <span className="text-slate-500">Outcome: </span>
                  {o.expected_outcome}
                </p>
              </li>
            ))}
          </ul>
        </Section>
      )}
    </div>
  );
}

function Meta({ icon, label }: { icon: React.ReactNode; label: string }) {
  return (
    <span className="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-2 py-1 text-slate-600">
      {icon}
      <span className="font-mono">{label}</span>
    </span>
  );
}

function Section({
  title,
  icon,
  count,
  children,
}: {
  title: string;
  icon: React.ReactNode;
  count?: number;
  children: React.ReactNode;
}) {
  return (
    <div className="card p-5">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2 text-slate-700">
          <span className="h-7 w-7 rounded-lg bg-brand-50 text-brand-700 flex items-center justify-center ring-1 ring-brand-100">
            {icon}
          </span>
          <h3 className="font-semibold">{title}</h3>
          {typeof count === "number" && (
            <span className="chip bg-slate-100 text-slate-600">{count}</span>
          )}
        </div>
      </div>
      {children}
    </div>
  );
}
