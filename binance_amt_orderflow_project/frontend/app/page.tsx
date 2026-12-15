"use client";
import Link from "next/link";
import { Explain } from "@/components/Explain";
import { Card, ErrorBox, Stat } from "@/components/ui";
import { cls, fmt, fmtSec, usePoll } from "@/lib/api";

export default function Overview() {
  const { data, error } = usePoll<any>("/api/overview", 5000);
  const a = data?.account;
  const p = data?.performance || {};
  const bot = data?.bot;
  const { data: health } = usePoll<any>("/api/health", 60000);
  return (
    <div>
      <h1>Overview</h1>
      <ErrorBox error={error} />
      {health?.db_recovered_from && (
        <div className="alert warn">The database failed its integrity check at startup. It was moved aside to <span className="mono">{health.db_recovered_from}</span> and a fresh database was created. Stored credentials, settings and history from the old file are not loaded.</div>
      )}
      {data && !data.connection?.credentials_saved && (
        <div className="alert info">No demo API credentials yet. Go to <Link href="/connection">Binance Connection</Link> to add Binance <b>Demo Trading</b> keys.</div>
      )}
      <div className="grid g4">
        <Stat label="Demo wallet balance (USDT)" value={a?.total_wallet_balance} />
        <Stat label="Available margin" value={a?.available_balance} />
        <Stat label="Unrealized P&L" value={a?.total_unrealized_pnl} tone={cls(a?.total_unrealized_pnl)} />
        <Stat label="Daily realized P&L" value={data?.daily_pnl} tone={cls(data?.daily_pnl)} />
        <Stat label="Total trades" value={p.total_trades} digits={0} />
        <Stat label="Win rate" value={p.win_rate} suffix="%" />
        <Stat label="Profit factor" value={p.profit_factor === "inf" ? "∞" : p.profit_factor} />
        <Stat label="Max drawdown" value={p.max_drawdown_pct} suffix="%" />
      </div>
      <div className="grid g2" style={{ marginTop: 14 }}>
        <Card title="Bot & connection">
          <table><tbody>
            <tr><td className="muted">Connection</td><td>{data?.connection?.connected ? <span className="pill ok">DEMO connected ({data.connection.api_key_masked})</span> : <span className="pill bad">not connected</span>}</td></tr>
            <tr><td className="muted">Bot status</td><td>{bot?.state} {bot?.degraded_reason && <span className="pill bad">{bot.degraded_reason}</span>}</td></tr>
            <tr><td className="muted">Mode</td><td>{bot?.mode === "demo_orders" ? "Demo orders" : "Signals only (forward test)"}</td></tr>
            <tr><td className="muted">Current market</td><td>{bot?.config?.symbols?.join(", ")} · {bot?.config?.interval}</td></tr>
            <tr><td className="muted">Active strategies</td><td className="small">{bot?.config?.strategies?.join(", ")}</td></tr>
            <tr><td className="muted">Open positions</td><td>{bot?.positions?.length ?? 0}</td></tr>
            <tr><td className="muted">Risk state</td><td className="small">{bot?.risk?.emergency_stop ? <span className="pill bad">EMERGENCY STOP</span> : bot?.risk?.halted_reason || "normal"}</td></tr>
          </tbody></table>
          {p.warnings?.length ? <div className="small warn" style={{ marginTop: 8 }}>{p.warnings[0]}</div> : null}
        </Card>
        <Card title="Current positions">
          {bot?.positions?.length ? (
            <table><thead><tr><th>Symbol</th><th className="num">Qty</th><th className="num">Entry</th><th className="num">Mark</th><th className="num">uPnL</th></tr></thead>
              <tbody>{bot.positions.map((x: any) => <tr key={x.symbol}><td>{x.symbol}</td><td className="num">{x.qty}</td><td className="num">{fmt(x.entry_price)}</td><td className="num">{fmt(x.mark_price)}</td><td className={`num ${cls(x.unrealized_pnl)}`}>{fmt(x.unrealized_pnl)}</td></tr>)}</tbody></table>
          ) : <div className="muted">No open demo positions tracked by the bot.</div>}
        </Card>
      </div>
      <Card title="Latest signals">
        {(data?.latest_signals || []).length === 0 && <div className="muted">No signals recorded yet. Start the bot (signals-only is fine) or use the Strategy Laboratory.</div>}
        {(data?.latest_signals || []).slice().reverse().map((s: any, i: number) => (
          <div key={i} style={{ borderTop: "1px solid var(--border)", padding: "8px 0" }}>
            <div className="small muted">{fmtSec(s.ts)} · {s.symbol} · {s.decision}</div>
            <Explain decision={s.explanation} compact />
          </div>
        ))}
      </Card>
    </div>
  );
}
