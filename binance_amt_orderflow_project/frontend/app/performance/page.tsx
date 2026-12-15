"use client";
import { LineChart } from "@/components/PriceChart";
import { Card, ErrorBox, Stat } from "@/components/ui";
import { cls, fmt, usePoll } from "@/lib/api";

export default function Performance() {
  const { data, error } = usePoll<any>("/api/performance", 15000);
  const m = data?.metrics || {};
  return (
    <div>
      <h1>Performance Reports</h1>
      <ErrorBox error={error} />
      <div className="alert info small">Source: {data?.source}. Backtest reports live on the Backtesting page.</div>
      {(m.warnings || []).map((w: string, i: number) => <div key={i} className="alert warn">{w}</div>)}
      <div className="grid g4">
        <Stat label="Net profit" value={m.net_profit} tone={cls(m.net_profit)} /><Stat label="Gross profit" value={m.gross_profit} /><Stat label="Gross loss" value={m.gross_loss} />
        <Stat label="Win rate" value={m.win_rate} suffix="%" /><Stat label="Profit factor" value={m.profit_factor === "inf" ? "∞" : m.profit_factor} /><Stat label="Max drawdown" value={m.max_drawdown_pct} suffix="%" />
        <Stat label="Sharpe" value={m.sharpe_ratio} /><Stat label="Sortino" value={m.sortino_ratio} /><Stat label="Avg planned R:R" value={m.avg_planned_risk_reward} />
        <Stat label="Avg duration (min)" value={m.avg_trade_duration_min} /><Stat label="Total trades" value={m.total_trades} digits={0} /><Stat label="Expectancy" value={m.expectancy} />
        <Stat label="Max consecutive wins" value={m.max_consecutive_wins} digits={0} /><Stat label="Max consecutive losses" value={m.max_consecutive_losses} digits={0} /><Stat label="Fees" value={m.total_fees} />
      </div>
      <div className="grid g2" style={{ marginTop: 14 }}>
        <Card title="Equity (realized, demo)">{data?.equity_curve?.length ? <LineChart points={data.equity_curve.map((p: any) => ({ time: p.ts, value: p.equity }))} /> : <div className="muted">No closed demo trades yet.</div>}</Card>
        <Card title="By strategy">
          <table><thead><tr><th>Strategy</th><th className="num">Trades</th><th className="num">Wins</th><th className="num">PnL</th></tr></thead>
            <tbody>{Object.entries(data?.by_strategy || {}).map(([k, v]: any) => <tr key={k}><td>{k}</td><td className="num">{v.trades}</td><td className="num">{v.wins}</td><td className={`num ${cls(v.pnl)}`}>{fmt(v.pnl)}</td></tr>)}</tbody></table>
        </Card>
      </div>
    </div>
  );
}
