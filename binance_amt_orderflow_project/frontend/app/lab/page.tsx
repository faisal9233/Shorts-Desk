"use client";
import { useEffect, useState } from "react";
import { Explain, StrategyDecision } from "@/components/Explain";
import { Card, ErrorBox, KV, SymbolBar } from "@/components/ui";
import { api, fmt, fmtSec, useMarketSelection, usePoll } from "@/lib/api";

const NUM_PARAMS = ["stop_atr_buffer", "rr_target", "min_rr", "max_holding_bars", "cooldown_bars", "min_rel_volume", "level_tolerance_atr"];

export default function Lab() {
  const sel = useMarketSelection();
  const docs = usePoll<any>("/api/strategies", 0);
  const saved = usePoll<any[]>("/api/lab/configs", 0);
  const fwd = usePoll<any[]>("/api/signals?limit=30&mode=signals_only", 15000);
  const [enabled, setEnabled] = useState<string[]>([]);
  const [params, setParams] = useState<Record<string, any>>({});
  const [mode, setMode] = useState("best");
  const [name, setName] = useState("my-config");
  const [result, setResult] = useState<any>(null);
  const [calib, setCalib] = useState<any>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (docs.data && enabled.length === 0) setEnabled(docs.data.strategies.map((s: any) => s.key));
  }, [docs.data, enabled.length]);
  const config = { strategies: enabled, strategy_params: params, combiner: { mode, min_agree: 2 } };
  const setParam = (k: string, p: string, v: any) => setParams({ ...params, [k]: { ...(params[k] || {}), [p]: v } });

  async function evaluate() {
    setBusy(true); setErr(null);
    try { setResult(await api("/api/lab/evaluate", { method: "POST", json: { symbol: sel.symbol, interval: sel.interval, config } })); }
    catch (e: any) { setErr(e.message); }
    setBusy(false);
  }
  async function save() {
    try { await api("/api/lab/configs", { method: "POST", json: { name, config } }); saved.reload(); } catch (e: any) { setErr(e.message); }
  }
  async function calibrate(side: string) {
    setBusy(true); setErr(null);
    try { setCalib(await api("/api/lab/calibrate-absorption", { method: "POST", json: { symbol: sel.symbol, interval: "15m", side, horizon: 6 } })); }
    catch (e: any) { setErr(e.message); }
    setBusy(false);
  }
  function load(c: any) {
    setEnabled(c.config.strategies || []); setParams(c.config.strategy_params || {}); setMode(c.config.combiner?.mode || "best"); setName(c.name);
  }
  function exportConfig() {
    const blob = new Blob([JSON.stringify(config, null, 2)], { type: "application/json" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = `${name}.json`; a.click();
  }
  return (
    <div>
      <h1>Strategy Research Laboratory</h1>
      <SymbolBar {...sel} />
      <ErrorBox error={err || docs.error} />
      <div className="grid g2">
        <Card title="Strategies (enable, tune, combine)">
          <div className="row" style={{ marginBottom: 10 }}>
            <div><label>Combination mode</label><select value={mode} onChange={(e) => setMode(e.target.value)}><option value="best">best (regime-prioritised single signal)</option><option value="consensus">consensus (≥2 agree)</option></select></div>
            <div><label>Config name</label><input value={name} onChange={(e) => setName(e.target.value)} /></div>
          </div>
          {(docs.data?.strategies || []).map((s: any) => (
            <details key={s.key} style={{ borderTop: "1px solid var(--border)", padding: "6px 0" }}>
              <summary><input type="checkbox" style={{ width: "auto", marginRight: 6 }} checked={enabled.includes(s.key)} onChange={(e) => setEnabled(e.target.checked ? [...enabled, s.key] : enabled.filter((k) => k !== s.key))} />{s.name}</summary>
              <p className="small">{s.description}</p>
              <div className="small"><b>Regimes:</b> {s.default_regimes.join(", ")}</div>
              <div className="small"><b>Entry:</b><ul>{s.entry_rules.map((r: string, i: number) => <li key={i}>{r}</li>)}</ul></div>
              <div className="small"><b>Exit:</b><ul>{s.exit_rules.map((r: string, i: number) => <li key={i}>{r}</li>)}</ul></div>
              <div className="small"><b>Invalidation:</b><ul>{s.invalidation_rules.map((r: string, i: number) => <li key={i}>{r}</li>)}</ul></div>
              <div className="row">{NUM_PARAMS.map((p) => (
                <div key={p}><label>{p}</label><input type="number" step="any" value={params[s.key]?.[p] ?? s.params[p]} onChange={(e) => setParam(s.key, p, Number(e.target.value))} /></div>
              ))}
                <div><label>target_mode</label><select value={params[s.key]?.target_mode ?? s.params.target_mode} onChange={(e) => setParam(s.key, "target_mode", e.target.value)}><option>level</option><option>rr</option></select></div>
                <div><label>delta confirmation</label><select value={String(params[s.key]?.require_delta_confirmation ?? s.params.require_delta_confirmation)} onChange={(e) => setParam(s.key, "require_delta_confirmation", e.target.value === "true")}><option>true</option><option>false</option></select></div>
              </div>
            </details>
          ))}
          <div className="row" style={{ marginTop: 10 }}>
            <button onClick={evaluate} disabled={busy}>Explain latest bar</button>
            <button className="secondary" onClick={save}>Save config</button>
            <button className="secondary" onClick={exportConfig}>Export JSON</button>
          </div>
          <p className="small muted">Run historical backtests of this configuration on the Backtesting page; run demo forward tests from the Automated Bot page (signals-only or demo orders).</p>
        </Card>
        <Card title="Explainable signal engine">
          {result ? <Explain decision={result} /> : <div className="muted">Click “Explain latest bar” to see WHY LONG / WHY SHORT / WHY NO TRADE with the exact evidence.</div>}
        </Card>
      </div>
      <div className="grid g2" style={{ marginTop: 14 }}>
        <Card title="Saved configurations">
          <table><tbody>{(saved.data || []).map((c: any) => (
            <tr key={c.id}><td>{c.name}</td><td className="small muted">{fmtSec(c.updated_at)}</td><td className="small">{(c.config.strategies || []).join(", ")}</td>
              <td><button className="secondary" onClick={() => load(c)}>Load</button></td>
              <td><button className="danger" onClick={async () => { await api(`/api/lab/configs/${encodeURIComponent(c.name)}`, { method: "DELETE" }); saved.reload(); }}>Delete</button></td></tr>
          ))}</tbody></table>
        </Card>
        <Card title="Indicator test: absorption threshold calibration">
          <p className="small">Forward-return study on downloaded 15m history: train = first 60%, validation = next 20% (last 20% untouched for out-of-sample).</p>
          <div className="row"><button onClick={() => calibrate("bull")} disabled={busy}>Calibrate bullish</button><button onClick={() => calibrate("bear")} disabled={busy}>Calibrate bearish</button></div>
          {calib && <>
            <div className="small" style={{ marginTop: 8 }}>Selected on training: <b>{String(calib.train.selected_threshold)}</b> (baseline hit rate {fmt((calib.train.baseline_hit_rate || 0) * 100)}%)</div>
            <table><thead><tr><th className="num">Thr</th><th className="num">Events</th><th className="num">Mean fwd ret</th><th className="num">Hit rate</th></tr></thead>
              <tbody>{calib.train.table.map((r: any) => <tr key={r.threshold}><td className="num">{r.threshold}</td><td className="num">{r.events}</td><td className="num">{fmt((r.mean_fwd_return ?? 0) * 100, 3)}%</td><td className="num">{fmt((r.hit_rate ?? 0) * 100)}%</td></tr>)}</tbody></table>
            <div className="small">Validation: <KV data={calib.validation.table[0]} /></div>
            <div className="small warn">{calib.note}</div>
          </>}
        </Card>
      </div>
      <Card title="Demo forward-test decisions (signals-only mode)">
        {(fwd.data || []).length === 0 && <div className="muted">None yet.</div>}
        {(fwd.data || []).map((s: any) => (
          <details key={s.id} style={{ borderTop: "1px solid var(--border)", padding: "4px 0" }}>
            <summary>{fmtSec(s.ts)} · {s.symbol} · {s.decision} {s.strategy ? `(${s.strategy})` : ""}</summary>
            <Explain decision={s.explanation} />
          </details>
        ))}
      </Card>
      {result?.strategies && <Card title="Raw per-strategy conditions">{result.strategies.map((d: any) => <StrategyDecision key={d.strategy} d={d} />)}</Card>}
    </div>
  );
}
