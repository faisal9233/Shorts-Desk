"use client";
import { LineChart } from "@/components/PriceChart";
import { Card, ErrorBox, KV, SymbolBar } from "@/components/ui";
import { fmt, fmtTime, useMarketSelection, usePoll } from "@/lib/api";

function AbsorptionCard({ a, title }: { a: any; title: string }) {
  if (!a) return null;
  return (
    <Card title={title}>
      <div className="stat"><div className="value">{fmt(a.score, 3)} <span className="small muted">{a.strength}</span></div></div>
      <div className="small">Confirmed: <b>{String(a.confirmed)}</b> · Order-book confirmation: <b>{a.book_confirmation ? "yes (observed)" : "not available / not confirmed"}</b></div>
      <div className="small muted">Threshold {a.threshold} {a.threshold_calibrated ? "(calibrated)" : "(UNCALIBRATED default — run calibration in the Lab)"}</div>
      <KV data={a.components} />
      <details><summary>supporting evidence</summary><KV data={a.evidence} /></details>
    </Card>
  );
}

export default function OrderFlow() {
  const sel = useMarketSelection();
  const { data: d, error } = usePoll<any>(`/api/analysis?symbol=${sel.symbol}&interval=${sel.interval}&limit=600`, 10000);
  const ob = usePoll<any>(`/api/orderbook?symbol=${sel.symbol}`, 5000);
  const delta = (d?.candles || []).map((c: any) => ({ time: c.open_time, value: c.delta ?? 0 }));
  const cvd = (d?.overlays || []).map((c: any) => ({ time: c.open_time, value: c.cvd ?? 0 }));
  const divs = (d?.events || []).filter((e: any) => e.event.includes("div") || e.event.includes("exhaustion") || e.event.includes("abs_"));
  return (
    <div>
      <h1>Order Flow</h1>
      <SymbolBar {...sel} />
      <ErrorBox error={error} />
      {d && <div className="alert info small">Aggressor-side source: <b>{d.flow_source}</b>. Kline taker-buy volume gives exact per-bar buy/sell aggression but not prices — see Footprint for price-level data from trades.</div>}
      <div className="grid g2">
        <Card title="Volume delta per bar (buy aggression − sell aggression)"><LineChart points={delta} histogram /></Card>
        <Card title="Cumulative volume delta (session reset)"><LineChart points={cvd} color="#a78bfa" /></Card>
      </div>
      <div className="grid g3" style={{ marginTop: 14 }}>
        <Card title="Trade aggression (last 50 bars)"><KV data={d?.aggression} /></Card>
        <AbsorptionCard a={d?.absorption?.latest?.bull} title="Bullish absorption (last bar)" />
        <AbsorptionCard a={d?.absorption?.latest?.bear} title="Bearish absorption (last bar)" />
      </div>
      <div className="grid g2" style={{ marginTop: 14 }}>
        <Card title="Divergence / exhaustion / absorption events">
          <table><tbody>{divs.slice(-30).reverse().map((e: any, i: number) => <tr key={i}><td className="small">{fmtTime(e.open_time)}</td><td>{e.event}</td><td className="num">{fmt(e.price)}</td></tr>)}</tbody></table>
        </Card>
        <Card title="Order book imbalance & liquidity zones (observed)">
          <div className="small">Imbalance (top 10): <b className="mono">{fmt(ob.data?.imbalance_10, 3)}</b> · bid depth ±0.2%: {fmt(ob.data?.bid_depth_0_2pct, 2)} · ask depth: {fmt(ob.data?.ask_depth_0_2pct, 2)}</div>
          <div className="small muted">{ob.data?.source}. Resting orders can be cancelled; zones are evidence, not guarantees.</div>
          <table><thead><tr><th>Side</th><th className="num">Price</th><th className="num">Qty</th><th className="num">× median</th></tr></thead>
            <tbody>{(ob.data?.liquidity_zones || []).map((z: any, i: number) => <tr key={i}><td className={z.side === "bid" ? "pos" : "neg"}>{z.side}</td><td className="num">{fmt(z.price)}</td><td className="num">{fmt(z.qty, 3)}</td><td className="num">{fmt(z.x_median, 1)}</td></tr>)}</tbody></table>
        </Card>
      </div>
      <Card title="Recent absorption candidates / confirmations">
        <table><thead><tr><th>Bar</th><th>Side</th><th className="num">Score</th><th>Strength</th><th>Confirmed</th><th>Book</th></tr></thead>
          <tbody>{(d?.absorption?.recent || []).slice().reverse().map((a: any, i: number) => <tr key={i}><td className="small">{fmtTime(a.open_time)}</td><td>{a.side}</td><td className="num">{fmt(a.score, 3)}</td><td>{a.strength}</td><td>{String(a.confirmed)}</td><td>{a.book_confirmation ? "yes" : "—"}</td></tr>)}</tbody></table>
      </Card>
    </div>
  );
}
