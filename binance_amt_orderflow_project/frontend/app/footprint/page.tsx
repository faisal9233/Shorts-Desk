"use client";
import { ProfileBars } from "@/components/ProfileBars";
import { Card, ErrorBox, SymbolBar } from "@/components/ui";
import { fmt, fmtTime, useMarketSelection, usePoll } from "@/lib/api";

export default function Footprint() {
  const sel = useMarketSelection("1m");
  const { data: d, error, loading } = usePoll<any>(`/api/footprint?symbol=${sel.symbol}&interval=${sel.interval}&bars=12`, 10000);
  return (
    <div>
      <h1>Footprint Charts</h1>
      <SymbolBar {...sel} intervals={["1m", "3m", "5m", "15m"]} />
      <ErrorBox error={error} />
      <div className="alert info small">Built only from <b>observed aggregate trades</b> (aggressor side from the <span className="mono">m</span> flag). Source: {d?.source || (loading ? "loading…" : "—")}. Bucket {d?.bucket}. Each cell: bid volume (aggressive sells) × ask volume (aggressive buys). Diagonal imbalance ratio {d?.params?.ratio}×, stacked ≥ {d?.params?.stack}.</div>
      <div className="fp-grid">
        {(d?.bars || []).map((b: any) => {
          const imb = new Map<number, string>();
          b.imbalances.forEach((i: any) => imb.set(i.price, i.side));
          const max = Math.max(1e-9, ...b.levels.map((l: any) => Math.max(l.bid_volume, l.ask_volume)));
          return (
            <div key={b.open_time} className="fp-bar">
              <div className="hdr">{fmtTime(b.open_time).slice(11)} · Δ <span className={b.delta >= 0 ? "pos" : "neg"}>{fmt(b.delta, 2)}</span> · vol {fmt(b.volume, 1)}</div>
              {b.levels.map((l: any) => (
                <div key={l.price} className="fp-row" style={{ background: l.price === b.poc ? "#3a2c0a" : undefined }}>
                  <span className="muted">{fmt(l.price, 2)}</span>
                  <span style={{ textAlign: "right", background: `rgba(239,79,95,${l.bid_volume / max * 0.6})`, fontWeight: imb.get(l.price) === "sell" ? 800 : 400 }}>{fmt(l.bid_volume, 2)}</span>
                  <span style={{ background: `rgba(38,194,129,${l.ask_volume / max * 0.6})`, fontWeight: imb.get(l.price) === "buy" ? 800 : 400 }}>{fmt(l.ask_volume, 2)}</span>
                </div>
              ))}
              {b.stacked_imbalances.length > 0 && <div className="small" style={{ padding: 4 }}>Stacked: {b.stacked_imbalances.map((s: any) => `${s.side} ${fmt(s.from)}–${fmt(s.to)} (${s.levels})`).join("; ")}</div>}
              {b.large_trades.length > 0 && <div className="small warn" style={{ padding: 4 }}>{(() => {
                const lt = b.large_trades as any[];
                const buys = lt.filter((t) => t.side === "buy").length;
                const top = lt.reduce((a, t) => (t.qty > a.qty ? t : a), lt[0]);
                return `Large trades: ${lt.length} (${buys} buy / ${lt.length - buys} sell) · max ${top.side} ${fmt(top.qty, 3)} @ ${fmt(top.price)}`;
              })()}</div>}
              {b.volume_clusters.length > 0 && <div className="small muted" style={{ padding: 4 }}>Clusters: {b.volume_clusters.map((c: any) => fmt(c.price)).join(", ")}</div>}
            </div>
          );
        })}
      </div>
      <div className="grid g2" style={{ marginTop: 14 }}>
        <Card title="Observed volume profile of these bars">
          {d?.profile && <ProfileBars rows={d.profile.rows} poc={d.profile.poc} vah={d.profile.vah} val={d.profile.val} label={`${d.profile.method} · POC ${fmt(d.profile.poc)} · VA ${fmt(d.profile.val)}–${fmt(d.profile.vah)}`} />}
        </Card>
      </div>
    </div>
  );
}
