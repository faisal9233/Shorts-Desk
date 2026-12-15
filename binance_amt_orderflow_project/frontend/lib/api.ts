"use client";
import { useCallback, useEffect, useRef, useState } from "react";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export async function api<T = any>(path: string, init?: RequestInit & { json?: unknown }): Promise<T> {
  const { json, ...rest } = init || {};
  const res = await fetch(path, {
    ...rest,
    headers: { ...(json !== undefined ? { "Content-Type": "application/json" } : {}), ...(rest.headers || {}) },
    body: json !== undefined ? JSON.stringify(json) : rest.body,
    cache: "no-store",
  });
  const text = await res.text();
  let data: any = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = text; }
  if (res.status === 401 && path !== "/api/auth/login" && typeof window !== "undefined"
      && window.location.pathname !== "/login") {
    // Hosted deployments require a login; send the user to it once and come back afterwards.
    const next = encodeURIComponent(window.location.pathname + window.location.search);
    window.location.replace(`/login?next=${next}`);
  }
  if (!res.ok) {
    const detail = data && typeof data === "object" ? data.detail ?? JSON.stringify(data) : String(data || res.statusText);
    throw new ApiError(res.status, typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return data as T;
}

/** Poll an endpoint. Returns {data, error, loading, reload}. intervalMs=0 disables polling. */
export function usePoll<T = any>(path: string | null, intervalMs = 5000) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const alive = useRef(true);
  const load = useCallback(async () => {
    if (!path) return;
    setLoading(true);
    try {
      const d = await api<T>(path);
      if (alive.current) { setData(d); setError(null); }
    } catch (e: any) {
      if (alive.current) setError(e.message || String(e));
    } finally {
      if (alive.current) setLoading(false);
    }
  }, [path]);
  useEffect(() => {
    alive.current = true;
    load();
    if (!intervalMs || !path) return () => { alive.current = false; };
    const id = setInterval(load, intervalMs);
    return () => { alive.current = false; clearInterval(id); };
  }, [load, intervalMs, path]);
  return { data, error, loading, reload: load };
}

/** Symbol/interval selection shared across pages (non-secret UI preference only). */
export function useMarketSelection(defaultInterval = "5m") {
  const [symbol, setSymbol] = useState("BTCUSDT");
  const [interval, setIntervalState] = useState(defaultInterval);
  useEffect(() => {
    const s = localStorage.getItem("bamt.symbol");
    const i = localStorage.getItem("bamt.interval");
    if (s) setSymbol(s);
    if (i) setIntervalState(i);
  }, []);
  return {
    symbol, interval,
    setSymbol: (s: string) => { const v = s.toUpperCase().replace(/[^A-Z0-9]/g, ""); setSymbol(v); localStorage.setItem("bamt.symbol", v); },
    setInterval: (i: string) => { setIntervalState(i); localStorage.setItem("bamt.interval", i); },
  };
}

export const fmt = (v: any, d = 2) => (v === null || v === undefined || Number.isNaN(v) ? "—" : typeof v === "number" ? v.toLocaleString(undefined, { maximumFractionDigits: d, minimumFractionDigits: Math.min(d, 2) }) : String(v));
export const fmtTime = (ms: number | null | undefined) => (ms ? new Date(ms).toISOString().replace("T", " ").slice(0, 16) + "Z" : "—");
export const fmtSec = (s: number | null | undefined) => (s ? fmtTime(s * 1000) : "—");
export const cls = (v: number | null | undefined) => (v === null || v === undefined ? "" : v > 0 ? "pos" : v < 0 ? "neg" : "");
