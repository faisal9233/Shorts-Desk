"use client";
import { fmt } from "@/lib/api";

/** Horizontal volume/TPO profile with POC and value area highlighted. */
export function ProfileBars({ rows, poc, vah, val, valueKey = "volume", maxRows = 80, label }: any) {
  if (!rows?.length) return <div className="muted">No profile data.</div>;
  const sorted = [...rows].sort((a: any, b: any) => b.price - a.price);
  const step = Math.ceil(sorted.length / maxRows);
  const shown = sorted.filter((_: any, i: number) => i % step === 0);
  const max = Math.max(...shown.map((r: any) => r[valueKey]));
  return (
    <div className="mono small">
      {label && <div className="muted" style={{ marginBottom: 4 }}>{label}</div>}
      {shown.map((r: any, i: number) => {
        const inVa = val !== null && vah !== null && r.price >= val && r.price < vah;
        const isPoc = poc !== null && Math.abs(r.price - poc) <= (shown[1] ? Math.abs(shown[0].price - shown[1].price) : 0);
        return (
          <div key={i} style={{ display: "grid", gridTemplateColumns: "90px 1fr 70px", alignItems: "center", gap: 6, height: 14 }}>
            <span className="muted">{fmt(r.price, 2)}</span>
            <div style={{ background: isPoc ? "#f5a524" : inVa ? "#2f6fd1" : "#2a3348", height: 10, width: `${(r[valueKey] / max) * 100}%` }} />
            <span>{r.letters ? r.letters.slice(0, 8) : fmt(r[valueKey], 1)}</span>
          </div>
        );
      })}
    </div>
  );
}
