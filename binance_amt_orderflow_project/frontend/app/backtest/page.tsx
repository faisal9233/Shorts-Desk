"use client";
import { useState } from "react";
import { LineChart } from "@/components/PriceChart";
import { Card, ErrorBox, Stat } from "@/components/ui";
import { api, cls, fmt, fmtSec, fmtTime, usePoll } from "@/lib/api";

const METRICS: [string, string, number?][] = [
  ["net_profit", "Net profit"], ["gross_profit", "Gross profit"], ["gross_loss", "Gross loss"], ["win_rate", "Win rate %"],
  ["profit_factor", "Profit factor"], ["max_drawdown_pct", "Max drawdown %"], ["sharpe_ratio", "Sharpe"], ["sortino_ratio", "Sortino"],
  ["avg_planned_risk_reward", "Avg planned R:R"], ["avg_r_multiple", "Avg R multiple"], ["avg_trade_duration_min", "Avg duration (min)"],
  ["total_trades", "Total trades", 0], ["expectancy", "Expectancy / trade"], ["max_consecutive_wins", "Max consec. wins", 0],
  ["max_consecutive_losses", "Max consec. losses", 0], ["total_fees", "Fees"], ["total_funding", "Funding"],
];

export default function Backtest() {
  const ds = usePoll<any[]>("/api/data/datasets", 0);
  const list = usePoll<any[]>("/api/backtests", 4000);
  const strategies = usePoll<any>("/api/strategies", 0);
  const [dl, setDl] = useState({ symbol: "BTCUSDT", interval: "15m", days: 90, source: "demo_rest" });
  const [cfg, setCfg] = useState<any>({ symbols: "BTCUSDT", interval: "15m", initial_equity: 10000, taker_fee_bps: 5, slippage_bps: 2, funding_mode: "historical", strategies: [] as string[] });
  const [sel, setSel] = useState<number | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const detail = usePoll<any>(sel ? `/api/backtests/${sel}` : null, 0);
  const r = detail.data?.result;

  async function download() {
    setBusy(true); setErr(null); setMsg(null);
    try { const res = await api("/api/data/download", { method: "POST", json: dl }); setMsg(`Downloaded ${res.bars} real bars (${res.source}).${res.funding_rows !== undefined ? ` Funding rows: ${res.funding_rows}.` : ""}`); ds.reload(); }
    catch (e: any) { setErr(e.message); }
    setBusy(false);
  }
  async function run() {
    setErr(null);
    try {
      const body = { ...cfg, symbols: String(cfg.symbols).split(",").map((s: string) => s.trim().toUpperCase()).filter(Boolean),
        strategies: cfg.strategies.length ? cfg.strategies : (strategies.data?.strategies || []).map((s: any) => s.key) };
      const res = await api("/api/backtests", { method: "POST", json: body });
      setSel(res.id); list.reload();
    } catch (e: any) { setErr(e.message); }
  }
  return (
    <div>
      <h1>Backtesting</h1>
      <ErrorBox error={err} />
      {msg && <div className="alert info">{msg}</div>}
      <div className="grid g2">
        <Card title="1. Historical data (real Binance data only)">
          <div className="row">
            <div><label>Symbol</label><input value={dl.symbol} onChange={(e) => setDl({ ...dl, symbol: e.target.value.toUpperCase() })} /></div>
            <div><label>Interval</label><select value={dl.interval} onChange={(e) => setDl({ ...dl, interval: e.target.value })}>{["1m", "5m", "15m", "30m", "1h", "4h"].map((i) => <option key={i}>{i}</option>)}</select></div>
            <div><label>Days</label><input type="number" value={dl.days} onChange={(e) => setDl({ ...dl, days: Number(e.target.value) })} /></div>
            <div><label>Source</label><select value={dl.source} onChange={(e) => setDl({ ...dl, source: e.target.value })}><option value="demo_rest">Demo REST klines</option><option value="archive">data.binance.vision archive</option></select></div>
          </div>
          <div style={{ marginTop: 8 }}><button onClick={download} disabled={busy}>{busy ? "Downloading…" : "Download"}</button></div>
          <table style={{ marginTop: 10 }}><thead><tr><th>Symbol</th><th>Int.</th><th>Source</th><th className="num">Bars</th><th>From</th><th>To</th></tr></thead>
            <tbody>{(ds.data || []).map((d: any, i: number) => <tr key={i}><td>{d.symbol}</td><td>{d.interval}</td><td>{d.source}</td><td className="num">{d.bars}</td><td className="small">{fmtTime(d.start)}</td><td className="small">{fmtTime(d.end)}</td></tr>)}</tbody></table>
        </Card>
        <Card title="2. Run backtest">
          <div className="row">
            <div><label>Symbols (comma separated)</label><input value={cfg.symbols} onChange={(e) => setCfg({ ...cfg, symbols: e.target.value })} /></div>
            <div><label>Interval</label><select value={cfg.interval} onChange={(e) => setCfg({ ...cfg, interval: e.target.value })}>{["1m", "5m", "15m", "30m", "1h", "4h"].map((i) => <option key={i}>{i}</option>)}</select></div>
            <div><label>Initial equity</label><input type="number" value={cfg.initial_equity} onChange={(e) => setCfg({ ...cfg, initial_equity: Number(e.target.value) })} /></div>
          </div>
          <div className="row" style={{ marginTop: 8 }}>
            <div><label>Taker fee (bps)</label><input type="number" step="0.1" value={cfg.taker_fee_bps} onChange={(e) => setCfg({ ...cfg, taker_fee_bps: Number(e.target.value) })} /></div>
            <div><label>Slippage (bps)</label><input type="number" step="0.1" value={cfg.slippage_bps} onChange={(e) => setCfg({ ...cfg, slippage_bps: Number(e.target.value) })} /></div>
            <div><label>Funding</label><select value={cfg.funding_mode} onChange={(e) => setCfg({ ...cfg, funding_mode: e.target.value })}><option value="historical">historical (if downloaded)</option><option value="constant">constant 0.01%/8h</option><option value="none">none</option></select></div>
          </div>
          <div className="small" style={{ marginTop: 8 }}>Strategies (none ticked = all):</div>
          <div className="row">{(strategies.data?.strategies || []).map((s: any) => (
            <label key={s.key} style={{ flex: "0 0 auto" }}><input type="checkbox" style={{ width: "auto" }} checked={cfg.strategies.includes(s.key)} onChange={(e) => setCfg({ ...cfg, strategies: e.target.checked ? [...cfg.strategies, s.key] : cfg.strategies.filter((k: string) => k !== s.key) })} /> {s.key}</label>
          ))}</div>
          <div style={{ marginTop: 8 }}><button onClick={run}>Run backtest</button></div>
          <p className="small muted">Entries fill at the next bar open + slippage; stop assumed before target inside one bar; train / validation / out-of-sample = 60 / 20 / 20% by time.</p>
        </Card>
      </div>
      <Card title="Runs">
        <table><thead><tr><th>#</th><th>When</th><th>Name</th><th>Status</th><th className="num">Trades</th><th className="num">Net</th><th className="num">PF</th><th></th></tr></thead>
          <tbody>{(list.data || []).map((b: any) => (
            <tr key={b.id}><td>{b.id}</td><td className="small">{fmtSec(b.ts)}</td><td>{b.name} {b.config.interval}</td>
              <td>{b.status === "error" ? <span className="neg small">{b.error}</span> : b.status}</td>
              <td className="num">{b.metrics?.total_trades ?? "—"}</td><td className={`num ${cls(b.metrics?.net_profit)}`}>{fmt(b.metrics?.net_profit)}</td><td className="num">{fmt(b.metrics?.profit_factor)}</td>
              <td><button className="secondary" onClick={() => { setSel(b.id); setTimeout(detail.reload, 0); }}>View</button></td></tr>
          ))}</tbody></table>
      </Card>
      {r && (
        <>
          {r.metrics.warnings?.map((w: string, i: number) => <div key={i} className="alert warn">{w}</div>)}
          <div className="grid g4" style={{ marginTop: 14 }}>
            {METRICS.slice(0, 8).map(([k, l, d]) => <Stat key={k} label={l} value={r.metrics[k] === "inf" ? "∞" : r.metrics[k]} digits={d ?? 2} />)}
          </div>
          <div className="grid g2" style={{ marginTop: 14 }}>
            <Card title="Equity curve" right={<span><a href={`/api/backtests/${sel}/trades.csv`}>trades.csv</a> · <a href={`/api/backtests/${sel}/report.json`}>report.json</a></span>}>
              <LineChart points={r.equity_curve.map((p: any) => ({ time: p.ts, value: p.equity }))} height={260} />
            </Card>
            <Card title="Train / validation / out-of-sample">
              <table><thead><tr><th>Metric</th>{Object.keys(r.splits).map((s) => <th key={s} className="num">{s}</th>)}</tr></thead>
                <tbody>{METRICS.map(([k, l, d]) => <tr key={k}><td className="muted">{l}</td>{Object.values(r.splits).map((m: any, i) => <td key={i} className="num">{m[k] === "inf" ? "∞" : fmt(m[k], d ?? 2)}</td>)}</tr>)}</tbody></table>
            </Card>
          </div>
          {r.strategy_comparison && <Card title="Strategy comparison (each strategy alone vs combined)">
            <table><thead><tr><th>Strategy</th><th className="num">Trades</th><th className="num">Net</th><th className="num">Win %</th><th className="num">PF</th><th className="num">Max DD %</th><th className="num">Sharpe</th><th className="num">Expectancy</th><th>Sample OK</th></tr></thead>
              <tbody>{r.strategy_comparison.map((s: any) => <tr key={s.strategy}><td>{s.strategy}</td><td className="num">{s.total_trades}</td><td className={`num ${cls(s.net_profit)}`}>{fmt(s.net_profit)}</td><td className="num">{fmt(s.win_rate)}</td><td className="num">{s.profit_factor === "inf" ? "∞" : fmt(s.profit_factor)}</td><td className="num">{fmt(s.max_drawdown_pct)}</td><td className="num">{fmt(s.sharpe_ratio)}</td><td className="num">{fmt(s.expectancy)}</td><td>{s.statistically_meaningful ? "yes" : <span className="warn">no</span>}</td></tr>)}</tbody></table>
          </Card>}
          <div className="grid g2" style={{ marginTop: 14 }}>
            <Card title="Assumptions & data provenance"><pre className="small mono" style={{ whiteSpace: "pre-wrap" }}>{JSON.stringify({ assumptions: r.assumptions, data: r.data_provenance }, null, 1)}</pre></Card>
            <Card title={`Trades (${r.trades.length})`}>
              <div className="table-wrap" style={{ maxHeight: 420, overflowY: "auto" }}><table><thead><tr><th>Entry</th><th>Strategy</th><th>Side</th><th className="num">PnL</th><th>Exit</th><th>Why</th></tr></thead>
                <tbody>{r.trades.slice().reverse().map((t: any, i: number) => <tr key={i}><td className="small">{fmtTime(t.entry_ts)}</td><td className="small">{t.strategy}</td><td>{t.side}</td><td className={`num ${cls(t.pnl)}`}>{fmt(t.pnl)}</td><td className="small">{t.exit_reason}</td><td className="small muted">{t.why}</td></tr>)}</tbody></table></div>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
