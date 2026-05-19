import type { HealthResponse } from "./types";

const BASE = import.meta.env.VITE_API_BASE ?? "";

export class ApiError extends Error {
  status: number;
  payload: unknown;
  constructor(message: string, status: number, payload: unknown) {
    super(message);
    this.status = status;
    this.payload = payload;
  }
}

async function request<T>(
  path: string,
  init: RequestInit & { json?: unknown } = {}
): Promise<{ data: T; ms: number; status: number }> {
  const { json, headers, ...rest } = init;
  const start = performance.now();
  const res = await fetch(`${BASE}${path}`, {
    ...rest,
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
      ...(headers ?? {}),
    },
    body: json !== undefined ? JSON.stringify(json) : (rest as RequestInit).body,
  });

  const ms = Math.round(performance.now() - start);
  const text = await res.text();
  let parsed: unknown = null;
  try {
    parsed = text ? JSON.parse(text) : null;
  } catch {
    parsed = text;
  }

  if (!res.ok) {
    const message =
      (parsed && typeof parsed === "object" && "detail" in parsed
        ? String((parsed as { detail: unknown }).detail)
        : undefined) ??
      `Request failed with status ${res.status}`;
    throw new ApiError(message, res.status, parsed);
  }

  return { data: parsed as T, ms, status: res.status };
}

export const api = {
  health: () => request<HealthResponse>("/api/v1/health"),
  analyze: (body: unknown) =>
    request<unknown>("/api/v1/analyze", { method: "POST", json: body }),
  analyzeBatch: (body: unknown) =>
    request<unknown>("/api/v1/analyze/batch", { method: "POST", json: body }),
  stream: (body: unknown) =>
    request<unknown>("/api/v1/monitor/stream", { method: "POST", json: body }),
  systemInfo: () => request<unknown>("/api/v1/system/info"),
  alarmInfo: (variable: string, bit: number) =>
    request<unknown>(
      `/api/v1/alarms/${encodeURIComponent(variable)}/${bit}`
    ),
};
