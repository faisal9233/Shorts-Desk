"use client";
import { Card, ErrorBox } from "@/components/ui";
import { api, cls, fmt, usePoll } from "@/lib/api";

export default function Positions() {
  const pos = usePoll<any[]>("/api/positions", 4000);
  const orders = usePoll<any>("/api/orders/open", 5000);
  async function close(sym: string) {
    if (!confirm(`Close the ${sym} demo position with a reduce-only market order and cancel its SL/TP?`)) return;
    try { alert(JSON.stringify(await api(`/api/positions/${sym}/close`, { method: "POST" }))); } catch (e: any) { alert(e.message); }
    pos.reload(); orders.reload();
  }
  return (
    <div>
      <h1>Open Positions</h1>
      <ErrorBox error={pos.error} />
      <Card title="Demo positions (from Binance /fapi/v3/positionRisk)">
        <table><thead><tr><th>Symbol</th><th className="num">Qty</th><th className="num">Entry</th><th className="num">Mark</th><th className="num">uPnL</th><th className="num">Liq. price</th><th className="num">Leverage</th><th></th></tr></thead>
          <tbody>{(pos.data || []).map((p: any) => (
            <tr key={p.symbol}><td>{p.symbol}</td><td className="num">{p.positionAmt}</td><td className="num">{fmt(Number(p.entryPrice))}</td><td className="num">{fmt(Number(p.markPrice))}</td>
              <td className={`num ${cls(Number(p.unRealizedProfit))}`}>{fmt(Number(p.unRealizedProfit))}</td><td className="num">{fmt(Number(p.liquidationPrice))}</td><td className="num">{p.leverage ?? "—"}</td>
              <td><button className="danger" onClick={() => close(p.symbol)}>Close</button></td></tr>
          ))}</tbody></table>
        {pos.data && pos.data.length === 0 && <div className="muted">No open demo positions.</div>}
      </Card>
      <div className="grid g2" style={{ marginTop: 14 }}>
        <Card title="Open orders"><pre className="small mono" style={{ whiteSpace: "pre-wrap" }}>{JSON.stringify(orders.data?.orders, null, 1)}</pre></Card>
        <Card title="Open conditional (algo) orders — exchange-side SL/TP"><pre className="small mono" style={{ whiteSpace: "pre-wrap" }}>{JSON.stringify(orders.data?.algo_orders, null, 1)}</pre></Card>
      </div>
    </div>
  );
}
