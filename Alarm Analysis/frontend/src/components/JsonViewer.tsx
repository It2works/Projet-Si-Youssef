import { useMemo, useState } from "react";
import { ChevronRight } from "lucide-react";

interface Props {
  data: unknown;
  rootLabel?: string;
  defaultOpenLevels?: number;
}

export function JsonViewer({ data, defaultOpenLevels = 2 }: Props) {
  return (
    <div className="json-area text-[12.5px] leading-relaxed text-slate-700">
      <Node value={data} depth={0} openTo={defaultOpenLevels} keyName="" isRoot />
    </div>
  );
}

interface NodeProps {
  value: unknown;
  depth: number;
  openTo: number;
  keyName: string;
  isRoot?: boolean;
  isLast?: boolean;
}

function Node({ value, depth, openTo, keyName, isRoot, isLast }: NodeProps) {
  const isObject = value !== null && typeof value === "object";
  const isArray = Array.isArray(value);
  const [open, setOpen] = useState(depth < openTo);

  const keyEl = !isRoot && keyName !== "" && (
    <span className="text-violet-700">"{keyName}"</span>
  );

  if (!isObject) {
    return (
      <div className="pl-1">
        {keyEl}
        {keyEl && <span className="text-slate-500">: </span>}
        <Primitive value={value} />
        {!isLast && <span className="text-slate-400">,</span>}
      </div>
    );
  }

  const entries = isArray
    ? (value as unknown[]).map((v, i) => [String(i), v] as const)
    : Object.entries(value as Record<string, unknown>);

  const open_b = isArray ? "[" : "{";
  const close_b = isArray ? "]" : "}";

  return (
    <div>
      <div
        className="flex items-center gap-1 cursor-pointer select-none hover:bg-slate-100/70 rounded px-1 -mx-1"
        onClick={() => setOpen((o) => !o)}
      >
        <ChevronRight
          className={`h-3.5 w-3.5 text-slate-400 transition-transform ${
            open ? "rotate-90" : ""
          }`}
        />
        {keyEl}
        {keyEl && <span className="text-slate-500">: </span>}
        <span className="text-slate-500">{open_b}</span>
        {!open && (
          <>
            <span className="text-slate-400 italic">
              {isArray
                ? `${entries.length} item${entries.length === 1 ? "" : "s"}`
                : `${entries.length} field${entries.length === 1 ? "" : "s"}`}
            </span>
            <span className="text-slate-500">{close_b}</span>
          </>
        )}
        {!isLast && !open && <span className="text-slate-400">,</span>}
      </div>

      {open && (
        <div
          className="ml-3 pl-3 border-l border-slate-200"
          style={{ marginLeft: 6 }}
        >
          {entries.map(([k, v], i) => (
            <Node
              key={k}
              keyName={k}
              value={v}
              depth={depth + 1}
              openTo={openTo}
              isLast={i === entries.length - 1}
            />
          ))}
          <div className="text-slate-500">
            {close_b}
            {!isLast && <span className="text-slate-400">,</span>}
          </div>
        </div>
      )}
    </div>
  );
}

function Primitive({ value }: { value: unknown }) {
  if (value === null) return <span className="text-slate-400 italic">null</span>;
  if (typeof value === "boolean")
    return <span className="text-amber-600">{String(value)}</span>;
  if (typeof value === "number")
    return <span className="text-cyan-700">{String(value)}</span>;
  if (typeof value === "string")
    return <span className="text-emerald-700">"{value}"</span>;
  return <span>{String(value)}</span>;
}

export function JsonRaw({ data }: { data: unknown }) {
  const text = useMemo(() => JSON.stringify(data, null, 2), [data]);
  return (
    <pre className="json-area whitespace-pre-wrap break-words text-slate-100 bg-slate-950 rounded-xl p-4 overflow-auto max-h-[600px]">
      {text}
    </pre>
  );
}
