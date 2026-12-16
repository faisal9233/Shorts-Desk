"use client";
import { PriceChart } from "@/components/PriceChart";
import { Card, ErrorBox, Stat, SymbolBar } from "@/components/ui";
import { fmt, useMarketSelection, usePoll } from "@/lib/api";

export default function LiveMarket() {
  const sel = useMarketSelection();
  const an = usePoll<any>(`/api/analysis?symbol=${sel.symbol}&interval=${sel.interval}&limit=500`, 10000);
  const tk = usePoll<any>(`/api/market/ticker?symbol=${sel.symbol}`, 3000);
  const ob = usePoll<any>(`/api/orderbook?symbol=${sel.symbol}`, 3000);
  const d = an.data;
  const last = d?.candles?.[d.candles.length - 1];
  return (
    <div>
      <h1>Live Market</h1>
      <SymbolBar {...sel} />
      <ErrorBox error={an.error || tk.error} />
      <div className="grid g4">
        <Stat label="Mark price" value={tk.data ? Number(tk.data.markPrice) : null} />
        <Stat label="Index price" value={tk.data ? Number(tk.data.indexPrice) : null} />
        <Stat label="Funding rate (last)" value={tk.data ? Number(tk.data.lastFundingRate) * 100 : null} digits={4} suffix="%" />
        <Stat label="Last closed bar close" value={last?.close} />
      </div>
      <div className="grid" style={{ gridTemplateColumns: "minmax(0,3fr) minmax(260px,1fr)", marginTop: 14 }}>
        <Card title={`${sel.symbol} ${sel.interval}`} right={<span className="small muted">{d?.data_source}</span>}>
          {d && <PriceChart candles={d.candles} overlays={d.overlays} overlayKeys={["vwap", "dpoc"]} />}
        </Card>
        <Card title="Order book" right={<span className={`pill ${ob.data?.synced ? "ok" : "amber"}`}>{ob.data?.synced ? "synced" : "snapshot"}</span>}>
          <div className="small muted" style={{ marginBottom: 6 }}>{ob.data?.source}</div>
          <table className="mono"><tbody>
            {(ob.data?.asks || []).slice(0, 12).reverse().map((a: any, i: number) => <tr key={"a" + i}><td className="neg">{fmt(a[0], 2)}</td><td className="num">{fmt(a[1], 3)}</td></tr>)}
            <tr><td colSpan={2} className="muted small">mid {fmt(ob.data?.mid, 2)} · imbalance(10) {fmt(ob.data?.imbalance_10, 3)}</td></tr>
            {(ob.data?.bids || []).slice(0, 12).map((b: any, i: number) => <tr key={"b" + i}><td className="pos">{fmt(b[0], 2)}</td><td className="num">{fmt(b[1], 3)}</td></tr>)}
          </tbody></table>
        </Card>
      </div>
    </div>
  );
}
