"use client";
import { useEffect, useState } from "react";
import { Card, ErrorBox, KV } from "@/components/ui";
import { api, fmtSec, usePoll } from "@/lib/api";

const FIELDS: [string, string][] = [
  ["risk_per_trade_pct", "Risk per trade (% equity)"], ["max_leverage", "Max leverage"], ["max_open_positions", "Max open positions"],
  ["max_daily_loss_pct", "Max daily loss %"], ["max_drawdown_pct", "Max drawdown %"], ["max_consecutive_losses", "Max consecutive losses"],
  ["max_trades_per_day", "Max trades per day"], ["cooldown_after_loss_min", "Cooldown after loss (min)"], ["min_risk_reward", "Min R:R"],
  ["max_data_staleness_s", "Max market-data age (s)"], ["max_api_failures", "Max consecutive API failures"],
  ["volatile_regime_risk_multiplier", "Volatile-regime risk multiplier (≤1)"],
];

export default function Risk() {
  const r = usePoll<any>("/api/risk", 5000);
  const ev = usePoll<any[]>("/api/risk/events?limit=100", 10000);
  const [form, setForm] = useState<any>(null);
  const [calc, setCalc] = useState({ equity: 10000, entry: 30000, stop: 29700, symbol: "BTCUSDT" });
  const [size, setSize] = useState<any>(null);
  const [err, setErr] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  useEffect(() => { if (r.data && !form) setForm(r.data.config); }, [r.data, form]);
  async function save() {
    setErr(null);
    try { setForm(await api("/api/risk/config", { method: "PUT", json: form })); setMsg("Risk settings saved."); r.reload(); } catch (e: any) { setErr(e.message); }
  }
  const st = r.data?.state;
  return (
    <div>
      <h1>Risk Management</h1>
      <ErrorBox error={err || r.error} />
      {msg && <div className="alert info">{msg}</div>}
      <div className="alert info small">The risk engine is independent of strategies. It never raises leverage or size after losses (no martingale), never adds to an open position (no averaging down), and blocks new entries during emergency stops, loss limits, stale data or API failures. Hard ceilings: {JSON.stringify(r.data?.hard_limits)}.</div>
      <div className="grid g2">
        <Card title="Parameters (conservative defaults)">
          {form && <div className="grid g3">{FIELDS.map(([k, l]) => (
            <div key={k}><label>{l}</label><input type="number" step="any" value={form[k]} onChange={(e) => setForm({ ...form, [k]: Number(e.target.value) })} /></div>
          ))}
            <div><label>Flatten positions on emergency stop</label><select value={String(form.flatten_on_emergency)} onChange={(e) => setForm({ ...form, flatten_on_emergency: e.target.value === "true" })}><option value="true">yes (close with reduce-only market)</option><option value="false">no (keep exchange-side SL/TP)</option></select></div>
            <div><label>Stop-loss required</label><input value="always (cannot be disabled)" disabled /></div>
          </div>}
          <div style={{ marginTop: 10 }}><button onClick={save}>Save risk settings</button></div>
        </Card>
        <Card title="Live risk state">
          {st && <>
            <div style={{ marginBottom: 8 }}>{st.emergency_stop ? <span className="pill bad">EMERGENCY STOP: {st.emergency_reason}</span> : <span className="pill ok">no emergency</span>} {st.halted_reason && <span className="pill bad">HALTED: {st.halted_reason}</span>}</div>
            <KV data={st} keys={["day", "day_start_equity", "day_realized_pnl", "trades_today", "consecutive_losses", "equity_peak"]} />
            <div className="row" style={{ marginTop: 8 }}>
              <button className="emergency" onClick={async () => { if (confirm("Trigger EMERGENCY STOP?")) { await api("/api/bot/emergency-stop", { method: "POST" }); r.reload(); } }}>EMERGENCY STOP</button>
              {st.emergency_stop && <button className="secondary" onClick={async () => { await api("/api/bot/clear-emergency", { method: "POST" }); r.reload(); }}>Clear emergency</button>}
              {st.halted_reason && <button className="secondary" onClick={async () => { if (confirm("Reset the drawdown/loss halt?")) { await api("/api/risk/reset-halt", { method: "POST" }); r.reload(); } }}>Reset halt</button>}
            </div>
          </>}
        </Card>
      </div>
      <div className="grid g2" style={{ marginTop: 14 }}>
        <Card title="Position size calculator">
          <div className="row">{(["equity", "entry", "stop"] as const).map((k) => <div key={k}><label>{k}</label><input type="number" value={calc[k]} onChange={(e) => setCalc({ ...calc, [k]: Number(e.target.value) })} /></div>)}
            <div><label>symbol (for exchange filters)</label><input value={calc.symbol} onChange={(e) => setCalc({ ...calc, symbol: e.target.value.toUpperCase() })} /></div></div>
          <div style={{ marginTop: 8 }}><button onClick={async () => { try { setSize(await api("/api/risk/position-size", { method: "POST", json: calc })); } catch (e: any) { setErr(e.message); } }}>Calculate</button></div>
          {size && <KV data={size} keys={["ok", "qty", "notional", "risk_amount", "leverage_required", "reasons"]} />}
        </Card>
        <Card title="Risk events">
          <div style={{ maxHeight: 360, overflowY: "auto" }}><table><tbody>{(ev.data || []).map((e: any) => <tr key={e.id}><td className="small">{fmtSec(e.ts)}</td><td>{e.event}</td><td><span className={`pill ${e.severity === "critical" ? "bad" : e.severity === "warning" ? "amber" : ""}`}>{e.severity}</span></td><td className="small muted">{e.detail}</td></tr>)}</tbody></table></div>
        </Card>
      </div>
    </div>
  );
}
