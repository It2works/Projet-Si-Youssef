import { useEffect, useMemo, useRef, useState } from "react";
import { AlertCircle, Check, Sparkles } from "lucide-react";

interface Props {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  height?: number;
}

export function JsonEditor({ value, onChange, placeholder, height = 360 }: Props) {
  const [focused, setFocused] = useState(false);
  const taRef = useRef<HTMLTextAreaElement>(null);

  const validation = useMemo(() => {
    if (!value.trim()) return { ok: false, msg: "empty", neutral: true };
    try {
      JSON.parse(value);
      return { ok: true as const, msg: "valid JSON", neutral: false };
    } catch (e) {
      return {
        ok: false as const,
        msg: e instanceof Error ? e.message : "invalid JSON",
        neutral: false,
      };
    }
  }, [value]);

  // Tab key inserts two spaces
  useEffect(() => {
    const el = taRef.current;
    if (!el) return;
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Tab") {
        e.preventDefault();
        const start = el.selectionStart;
        const end = el.selectionEnd;
        const next = value.substring(0, start) + "  " + value.substring(end);
        onChange(next);
        requestAnimationFrame(() => {
          el.selectionStart = el.selectionEnd = start + 2;
        });
      }
    };
    el.addEventListener("keydown", handler);
    return () => el.removeEventListener("keydown", handler);
  }, [value, onChange]);

  const handleFormat = () => {
    try {
      const obj = JSON.parse(value);
      onChange(JSON.stringify(obj, null, 2));
    } catch {
      // ignore
    }
  };

  return (
    <div
      className={`relative rounded-xl border bg-slate-950 transition-all ${
        focused ? "border-brand-500 shadow-glow" : "border-slate-200"
      }`}
    >
      <div className="flex items-center justify-between px-3 py-2 border-b border-slate-800/60">
        <div className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-rose-400/80"></span>
          <span className="h-2.5 w-2.5 rounded-full bg-amber-400/80"></span>
          <span className="h-2.5 w-2.5 rounded-full bg-emerald-400/80"></span>
          <span className="ml-3 text-xs text-slate-400 font-mono">
            request.json
          </span>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleFormat}
            disabled={!validation.ok}
            className="text-xs font-medium text-slate-300 hover:text-white disabled:opacity-40 disabled:cursor-not-allowed inline-flex items-center gap-1"
            title="Format JSON"
          >
            <Sparkles className="h-3.5 w-3.5" />
            Format
          </button>
          {validation.neutral ? null : validation.ok ? (
            <span className="chip bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
              <Check className="h-3 w-3" /> valid
            </span>
          ) : (
            <span
              className="chip bg-rose-500/10 text-rose-400 border border-rose-500/30 max-w-[260px] truncate"
              title={validation.msg}
            >
              <AlertCircle className="h-3 w-3 shrink-0" />
              <span className="truncate">{validation.msg}</span>
            </span>
          )}
        </div>
      </div>

      <textarea
        ref={taRef}
        spellCheck={false}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onFocus={() => setFocused(true)}
        onBlur={() => setFocused(false)}
        placeholder={placeholder}
        style={{ height }}
        className="json-area w-full bg-transparent text-slate-100 placeholder-slate-500 px-4 py-3 outline-none resize-none"
      />
    </div>
  );
}
