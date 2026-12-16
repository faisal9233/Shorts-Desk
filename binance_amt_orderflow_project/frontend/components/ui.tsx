"use client";
import { ReactNode } from "react";
import { fmt } from "@/lib/api";

export function Stat({ label, value, digits = 2, tone, suffix = "" }: { label: string; value: any; digits?: number; tone?: string; suffix?: string }) {
  return (
    <div className="card stat">
      <div className="label">{label}</div>
      <div className={`value ${tone || ""}`}>{typeof value === "number" ? fmt(value, digits) + suffix : value ?? "—"}</div>
    </div>
  );
}

export function Card({ title, children, right }: { title?: string; children: ReactNode; right?: ReactNode }) {
  return (
    <section className="card">
      {(title || right) && <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>{title && <h2>{title}</h2>}{right}</div>}
      {children}
    </section>
  );
}

export function ErrorBox({ error }: { error?: string | null }) {
  if (!error) return null;
  return <div className="alert error">{error}</div>;
}

export function SymbolBar({ symbol, interval, setSymbol, setInterval, intervals = ["1m", "5m", "15m", "30m", "1h", "4h"], extra }: any) {
  return (
    <div className="row" style={{ marginBottom: 12, maxWidth: 720 }}>
      <div><label>Symbol (USDⓈ-M perpetual)</label><input value={symbol} onChange={(e) => setSymbol(e.target.value)} /></div>
      <div><label>Interval</label>
        <select value={interval} onChange={(e) => setInterval(e.target.value)}>{intervals.map((i: string) => <option key={i}>{i}</option>)}</select>
      </div>
      {extra}
    </div>
  );
}

export function KV({ data, keys }: { data: any; keys?: string[] }) {
  if (!data) return <div className="muted">—</div>;
  const ks = keys || Object.keys(data);
  return (
    <table><tbody>{ks.map((k) => (
      <tr key={k}><td className="muted">{k}</td><td className="num">{typeof data[k] === "object" && data[k] !== null ? JSON.stringify(data[k]) : fmt(data[k], 4)}</td></tr>
    ))}</tbody></table>
  );
}

export function Checks({ checks }: { checks?: { name: string; passed: boolean; detail: any }[] }) {
  if (!checks) return null;
  return (
    <table><tbody>{checks.map((c, i) => (
      <tr key={i}><td><span className={`pill ${c.passed ? "ok" : "bad"}`}>{c.passed ? "PASS" : "FAIL"}</span></td><td>{c.name}</td>
        <td className="small muted">{typeof c.detail === "object" ? JSON.stringify(c.detail) : String(c.detail)}</td></tr>
    ))}</tbody></table>
  );
}
