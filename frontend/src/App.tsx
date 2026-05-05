import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertCircle,
  Code2,
  Copy,
  Download,
  Eye,
  BookOpen,
  Layers,
  Loader2,
  Play,
  RefreshCcw,
  Send,
  Sparkles,
  Workflow,
  Zap,
} from "lucide-react";
import { JsonEditor } from "./components/JsonEditor";
import { JsonViewer, JsonRaw } from "./components/JsonViewer";
import { AnalysisCard } from "./components/AnalysisCard";
import { api, ApiError } from "./api";
import type { AlarmAnalysis, HealthResponse } from "./types";
import { EXAMPLES } from "./examples";

type TabKey = "analyze" | "batch" | "stream";

const TABS: { id: TabKey; label: string; icon: React.ReactNode; description: string }[] = [
  {
    id: "analyze",
    label: "Single Analysis",
    icon: <Zap className="h-4 w-4" />,
    description: "Analyze a single alarm event with full recommendations.",
  },
  {
    id: "batch",
    label: "Batch Analysis",
    icon: <Layers className="h-4 w-4" />,
    description: "Correlate up to 50 alarms and prioritize actions.",
  },
  {
    id: "stream",
    label: "Stream Monitor",
    icon: <Workflow className="h-4 w-4" />,
    description: "Real-time stream alarm assessment with predictive trend.",
  },
];

export default function App() {
  const [tab, setTab] = useState<TabKey>("analyze");
  const [body, setBody] = useState<string>(
    () => JSON.stringify(EXAMPLES.analyze.body, null, 2)
  );

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<unknown>(null);
  const [latencyMs, setLatencyMs] = useState<number | null>(null);
  const [statusCode, setStatusCode] = useState<number | null>(null);

  const [responseView, setResponseView] = useState<"pretty" | "tree" | "raw">(
    "pretty"
  );

  // Health
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);

  const fetchHealth = async () => {
    try {
      const r = await api.health();
      setHealth(r.data);
      setHealthError(null);
    } catch (e) {
      setHealthError(e instanceof Error ? e.message : "unreachable");
      setHealth(null);
    }
  };

  useEffect(() => {
    fetchHealth();
    const id = setInterval(fetchHealth, 15000);
    return () => clearInterval(id);
  }, []);

  // Update example when tab changes
  useEffect(() => {
    setResponse(null);
    setError(null);
    setLatencyMs(null);
    setStatusCode(null);
    setBody(JSON.stringify(EXAMPLES[tab].body, null, 2));
  }, [tab]);

  const isAnalysisShape = useMemo(() => {
    if (!response || typeof response !== "object") return false;
    const r = response as Record<string, unknown>;
    return (
      "alarm_id" in r &&
      "severity" in r &&
      "recommendations" in r &&
      "system" in r
    );
  }, [response]);

  const handleSend = async () => {
    let parsed: unknown;
    try {
      parsed = JSON.parse(body);
    } catch (e) {
      setError(
        "Invalid JSON: " + (e instanceof Error ? e.message : "could not parse")
      );
      return;
    }
    setLoading(true);
    setError(null);
    setResponse(null);
    setLatencyMs(null);
    setStatusCode(null);

    try {
      const r =
        tab === "analyze"
          ? await api.analyze(parsed)
          : tab === "batch"
            ? await api.analyzeBatch(parsed)
            : await api.stream(parsed);

      setResponse(r.data);
      setLatencyMs(r.ms);
      setStatusCode(r.status);
    } catch (e) {
      if (e instanceof ApiError) {
        setError(e.message);
        setStatusCode(e.status);
        if (e.payload) setResponse(e.payload);
      } else {
        setError(e instanceof Error ? e.message : "Request failed");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleLoadExample = () => {
    setBody(JSON.stringify(EXAMPLES[tab].body, null, 2));
  };

  const handleCopyResponse = async () => {
    if (response === null) return;
    await navigator.clipboard.writeText(JSON.stringify(response, null, 2));
  };

  const handleDownloadResponse = () => {
    if (response === null) return;
    const blob = new Blob([JSON.stringify(response, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${tab}-response.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Header health={health} healthError={healthError} onRefresh={fetchHealth} />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Hero />

        {/* Tabs */}
        <div className="mt-8 flex flex-wrap gap-2">
          {TABS.map((t) => {
            const active = tab === t.id;
            return (
              <button
                key={t.id}
                onClick={() => setTab(t.id)}
                className={`group inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-medium transition-all border ${
                  active
                    ? "bg-slate-900 text-white border-slate-900 shadow-soft"
                    : "bg-white/70 text-slate-700 border-slate-200 hover:bg-white hover:border-slate-300"
                }`}
              >
                <span
                  className={`${
                    active ? "text-white" : "text-brand-600"
                  } transition-colors`}
                >
                  {t.icon}
                </span>
                {t.label}
              </button>
            );
          })}
        </div>
        <p className="mt-2 text-sm text-slate-500">{TABS.find((t) => t.id === tab)?.description}</p>

        {/* Workspace */}
        <div className="mt-6 grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Request */}
          <div className="card p-5 animate-slide-up">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <span className="h-8 w-8 rounded-lg bg-brand-50 text-brand-700 flex items-center justify-center ring-1 ring-brand-100">
                  <Code2 className="h-4 w-4" />
                </span>
                <div>
                  <h2 className="font-semibold text-slate-900">Request</h2>
                  <p className="text-xs text-slate-500">
                    POST <span className="font-mono">{endpointFor(tab)}</span>
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <button
                  className="btn-secondary"
                  onClick={handleLoadExample}
                  type="button"
                >
                  <Sparkles className="h-4 w-4" />
                  Example
                </button>
                <button
                  className="btn-primary"
                  onClick={handleSend}
                  disabled={loading}
                >
                  {loading ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Send className="h-4 w-4" />
                  )}
                  {loading ? "Sending..." : "Send"}
                </button>
              </div>
            </div>

            <JsonEditor value={body} onChange={setBody} height={480} />

            <div className="mt-3 flex items-center justify-between text-xs text-slate-500">
              <span>
                Press <kbd className="px-1.5 py-0.5 rounded bg-slate-100 border border-slate-200 font-mono">Tab</kbd> to indent.
              </span>
              <span>
                {body.length.toLocaleString()} chars
              </span>
            </div>
          </div>

          {/* Response */}
          <div className="card p-5 animate-slide-up">
            <div className="flex items-center justify-between mb-3 gap-2 flex-wrap">
              <div className="flex items-center gap-2">
                <span className="h-8 w-8 rounded-lg bg-emerald-50 text-emerald-700 flex items-center justify-center ring-1 ring-emerald-100">
                  <Eye className="h-4 w-4" />
                </span>
                <div>
                  <h2 className="font-semibold text-slate-900">Response</h2>
                  <p className="text-xs text-slate-500 flex items-center gap-2">
                    {statusCode !== null && (
                      <span
                        className={`chip ${
                          statusCode < 300
                            ? "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200"
                            : statusCode < 500
                              ? "bg-amber-50 text-amber-700 ring-1 ring-amber-200"
                              : "bg-rose-50 text-rose-700 ring-1 ring-rose-200"
                        }`}
                      >
                        {statusCode}
                      </span>
                    )}
                    {latencyMs !== null && (
                      <span className="chip bg-slate-100 text-slate-600">
                        {latencyMs} ms
                      </span>
                    )}
                    {response === null && !error && "Waiting for request..."}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-1">
                <SegmentBtn
                  active={responseView === "pretty"}
                  onClick={() => setResponseView("pretty")}
                >
                  Pretty
                </SegmentBtn>
                <SegmentBtn
                  active={responseView === "tree"}
                  onClick={() => setResponseView("tree")}
                >
                  Tree
                </SegmentBtn>
                <SegmentBtn
                  active={responseView === "raw"}
                  onClick={() => setResponseView("raw")}
                >
                  Raw
                </SegmentBtn>

                <span className="mx-1 h-5 w-px bg-slate-200"></span>

                <button
                  className="btn-ghost px-2 py-2"
                  onClick={handleCopyResponse}
                  disabled={response === null}
                  title="Copy"
                >
                  <Copy className="h-4 w-4" />
                </button>
                <button
                  className="btn-ghost px-2 py-2"
                  onClick={handleDownloadResponse}
                  disabled={response === null}
                  title="Download JSON"
                >
                  <Download className="h-4 w-4" />
                </button>
              </div>
            </div>

            <div className="min-h-[480px]">
              {error && (
                <div className="rounded-xl bg-rose-50 border border-rose-200 text-rose-800 p-4 text-sm flex items-start gap-2 animate-fade-in">
                  <AlertCircle className="h-4 w-4 mt-0.5 shrink-0" />
                  <div>
                    <div className="font-semibold">Request failed</div>
                    <div className="opacity-90 break-words">{error}</div>
                  </div>
                </div>
              )}

              {!error && response === null && !loading && (
                <EmptyState />
              )}

              {loading && <LoadingState />}

              {response !== null && responseView === "pretty" && (
                <>
                  {isAnalysisShape ? (
                    <AnalysisCard data={response as AlarmAnalysis} />
                  ) : (
                    <JsonViewer data={response} defaultOpenLevels={3} />
                  )}
                </>
              )}

              {response !== null && responseView === "tree" && (
                <div className="rounded-xl border border-slate-200 bg-white p-4 max-h-[600px] overflow-auto">
                  <JsonViewer data={response} defaultOpenLevels={2} />
                </div>
              )}

              {response !== null && responseView === "raw" && (
                <JsonRaw data={response} />
              )}
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}

function endpointFor(tab: TabKey) {
  if (tab === "analyze") return "/api/v1/analyze";
  if (tab === "batch") return "/api/v1/analyze/batch";
  return "/api/v1/monitor/stream";
}

function SegmentBtn({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      onClick={onClick}
      className={`text-xs font-medium px-2.5 py-1.5 rounded-lg transition-colors ${
        active
          ? "bg-slate-900 text-white"
          : "text-slate-600 hover:bg-slate-100"
      }`}
    >
      {children}
    </button>
  );
}

function Header({
  health,
  healthError,
  onRefresh,
}: {
  health: HealthResponse | null;
  healthError: string | null;
  onRefresh: () => void;
}) {
  const ok = !!health && health.status === "healthy";
  const degraded = !!health && health.status !== "healthy";

  return (
    <header className="sticky top-0 z-40 backdrop-blur bg-white/70 border-b border-slate-200/70">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-brand-600 to-indigo-600 text-white flex items-center justify-center shadow-glow">
            <Activity className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-base font-semibold text-slate-900 leading-tight">
              Alarm Analyzer
            </h1>
            <p className="text-[11px] text-slate-500 leading-tight">
              Industrial AI · Qwen 2.5
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <div
            className={`hidden sm:flex items-center gap-2 chip ring-1 ${
              ok
                ? "bg-emerald-50 text-emerald-700 ring-emerald-200"
                : degraded
                  ? "bg-amber-50 text-amber-700 ring-amber-200"
                  : "bg-rose-50 text-rose-700 ring-rose-200"
            }`}
            title={
              health
                ? `model: ${health.model_loaded ? "ready" : "not loaded"} · kb: ${
                    health.knowledge_base_loaded ? "loaded" : "missing"
                  } · ${health.total_alarms_known} alarms`
                : healthError ?? "checking…"
            }
          >
            <span
              className={`h-2 w-2 rounded-full animate-pulse-slow ${
                ok ? "bg-emerald-500" : degraded ? "bg-amber-500" : "bg-rose-500"
              }`}
            />
            {ok
              ? `Healthy · v${health!.version}`
              : degraded
                ? `Degraded · v${health!.version}`
                : "Offline"}
          </div>

          <button
            onClick={onRefresh}
            className="btn-ghost px-2 py-2"
            title="Refresh health"
          >
            <RefreshCcw className="h-4 w-4" />
          </button>

          <a
            href={(import.meta.env.VITE_API_BASE ?? "http://localhost:8000") + "/docs"}
            target="_blank"
            rel="noreferrer"
            className="btn-secondary hidden sm:inline-flex"
          >
            <BookOpen className="h-4 w-4" /> API Docs
          </a>
        </div>
      </div>
    </header>
  );
}

function Hero() {
  return (
    <section className="rounded-3xl bg-gradient-to-br from-slate-900 via-slate-900 to-indigo-900 text-white p-8 sm:p-10 shadow-soft relative overflow-hidden">
      <div
        aria-hidden
        className="absolute -right-20 -top-20 h-64 w-64 rounded-full bg-brand-500/20 blur-3xl"
      />
      <div
        aria-hidden
        className="absolute -left-20 -bottom-20 h-64 w-64 rounded-full bg-indigo-500/20 blur-3xl"
      />

      <div className="relative">
        <span className="chip bg-white/10 text-white/80 ring-1 ring-white/20 backdrop-blur">
          <Sparkles className="h-3 w-3" /> Production console
        </span>
        <h2 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight">
          Diagnose industrial alarms in seconds.
        </h2>
        <p className="mt-2 max-w-2xl text-white/70">
          Send an alarm payload to the Qwen-powered analysis API and instantly
          inspect prioritized maintenance, safety, and operational
          recommendations — backed by a 320+ pattern knowledge base.
        </p>
        <div className="mt-5 flex flex-wrap items-center gap-4 text-xs text-white/70">
          <span className="inline-flex items-center gap-1.5">
            <Play className="h-3.5 w-3.5" /> Live request console
          </span>
          <span className="inline-flex items-center gap-1.5">
            <Layers className="h-3.5 w-3.5" /> Single · Batch · Stream
          </span>
          <span className="inline-flex items-center gap-1.5">
            <Zap className="h-3.5 w-3.5" /> Sub-second routing
          </span>
        </div>
      </div>
    </section>
  );
}

function EmptyState() {
  return (
    <div className="h-full flex flex-col items-center justify-center text-center py-20 text-slate-500">
      <div className="h-12 w-12 rounded-2xl bg-slate-100 flex items-center justify-center mb-3">
        <Send className="h-5 w-5 text-slate-400" />
      </div>
      <p className="text-sm font-medium text-slate-700">No response yet</p>
      <p className="text-xs mt-1">
        Edit the JSON on the left, then press{" "}
        <span className="font-semibold text-slate-700">Send</span> to call the
        API.
      </p>
    </div>
  );
}

function LoadingState() {
  return (
    <div className="h-full flex flex-col items-center justify-center py-20 text-slate-500">
      <Loader2 className="h-6 w-6 animate-spin text-brand-600" />
      <p className="text-sm mt-2">Analyzing alarm…</p>
    </div>
  );
}

function Footer() {
  return (
    <footer className="border-t border-slate-200/70 mt-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
        <p>© {new Date().getFullYear()} Industrial Alarm Analyzer</p>
        <p className="font-mono">FastAPI · Qwen 2.5 7B · React + Vite</p>
      </div>
    </footer>
  );
}
