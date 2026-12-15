"use client";
import { useState } from "react";
import { Explain } from "@/components/Explain";
import { Card, ErrorBox } from "@/components/ui";
import { cls, fmt, fmtSec, fmtTime, usePoll } from "@/lib/api";

export default function Trades() {
  const trades = usePoll<any[]>("/api/trades?limit=500", 10000);
  const local = usePoll<any[]>("/api/orders/local?limit=200", 10000);
  const [sym, setSym] = useState("BTCUSDT");
  const hist = usePoll<any[]>(`/api/orders/history?symbol=${sym}&limit=100`, 0);
  return (
    <div>
      <h1>Trade History</h1>
      <ErrorBox error={trades.error} />
      <Card title="Bot demo trades (recorded from Binance fills)">
        <div className="table-wrap"><table><thead><tr><th>Entry</th><th>Exit</th><th>Symbol</th><th>Strategy</th><th>Side</th><th className="num">Qty</th><th className="num">Entry px</th><th className="num">Exit px</th><th className="num">Stop</th><th className="num">TP</th><th className="num">PnL</th><th className="num">Fees</th><th>Reason</th><th>Status</th></tr></thead>
          <tbody>{(trades.data || []).map((t: any) => (
            <tr key={t.id}><td className="small">{fmtSec(t.entry_ts)}</td><td className="small">{fmtSec(t.exit_ts)}</td><td>{t.symbol}</td><td className="small">{t.strategy}</td><td>{t.side}</td>
              <td className="num">{t.qty}</td><td className="num">{fmt(t.entry_price)}</td><td className="num">{fmt(t.exit_price)}</td><td className="num">{fmt(t.stop_price)}</td><td className="num">{fmt(t.tp_price)}</td>
              <td className={`num ${cls(t.pnl)}`}>{fmt(t.pnl)}</td><td className="num">{fmt(t.fees, 4)}</td><td className="small">{t.exit_reason}</td><td>{t.status}
                {t.explanation && <details><summary>why</summary><Explain decision={t.explanation} compact /></details>}</td></tr>
          ))}</tbody></table></div>
      </Card>
      <Card title="Local order audit (idempotent client order ids)">
        <div className="table-wrap"><table><thead><tr><th>Time</th><th>Client id</th><th>Symbol</th><th>Side</th><th>Type</th><th>Purpose</th><th className="num">Qty</th><th>Status</th><th className="num">Executed</th><th className="num">Avg</th></tr></thead>
          <tbody>{(local.data || []).map((o: any) => <tr key={o.id}><td className="small">{fmtSec(o.ts)}</td><td className="mono small">{o.client_order_id}</td><td>{o.symbol}</td><td>{o.side}</td><td>{o.type}</td><td className="small">{o.purpose}</td><td className="num">{o.qty}</td><td>{o.status}</td><td className="num">{o.executed_qty}</td><td className="num">{fmt(o.avg_price)}</td></tr>)}</tbody></table></div>
      </Card>
      <Card title="Exchange order history (GET /fapi/v1/allOrders)" right={<input style={{ width: 140 }} value={sym} onChange={(e) => setSym(e.target.value.toUpperCase())} />}>
        <ErrorBox error={hist.error} />
        <div className="table-wrap"><table><thead><tr><th>Time</th><th>Client id</th><th>Side</th><th>Type</th><th>Status</th><th className="num">Qty</th><th className="num">Executed</th><th className="num">Avg</th></tr></thead>
          <tbody>{(hist.data || []).slice().reverse().map((o: any) => <tr key={o.orderId}><td className="small">{fmtTime(o.time)}</td><td className="mono small">{o.clientOrderId}</td><td>{o.side}</td><td>{o.type}</td><td>{o.status}</td><td className="num">{o.origQty}</td><td className="num">{o.executedQty}</td><td className="num">{o.avgPrice}</td></tr>)}</tbody></table></div>
      </Card>
    </div>
  );
}
