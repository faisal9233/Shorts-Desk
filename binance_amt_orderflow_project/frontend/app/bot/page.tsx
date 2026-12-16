"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { Explain } from "@/components/Explain";
import { Card, Checks, ErrorBox } from "@/components/ui";
import { api, fmtSec, usePoll } from "@/lib/api";

export default function Bot() {
  const bot = usePoll<any>("/api/bot", 3000);
  const strategies = usePoll<any>("/api/strategies", 0);
  const [cfg, setCfg] = useState<any>(null);
  const [pf, setPf] = useState<any>(null);
  const [err, setErr] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const b = bot.data;
  useEffect(() => { if (b && !cfg) setCfg({ ...b.config, symbols: b.config.symbols.join(",") }); }, [b, cfg]);
  const running = b && ["RUNNING", "PAUSED", "STARTING"].includes(b.state);

  async function act(action: string) {
    setErr(null); setMsg(null);
    if (action === "emergency-stop" && !confirm("EMERGENCY STOP: block all new entries and close all bot demo positions now?")) return;
    try {
      const res = await api(`/api/bot/${action}`, { method: "POST" });
      if (action === "start") { setPf(res.preflight); if (!res.started) setErr("Bot did not start — see failed checks."); }
      else setMsg(`${action}: ${JSON.stringify(res)}`);
    } catch (e: any) { setErr(e.message); }
    bot.reload();
  }
  async function saveCfg() {
    setErr(null);
    try {
      await api("/api/bot/config", { method: "PUT", json: { ...cfg, symbols: String(cfg.symbols).split(",").map((s: string) => s.trim().toUpperCase()).filter(Boolean) } });
      setMsg("Configuration saved."); bot.reload();
    } catch (e: any) { setErr(e.message); }
  }
  return (
    <div>
      <h1>Automated Bot</h1>
      <ErrorBox error={err || bot.error} />
      {msg && <div className="alert info small mono">{msg}</div>}
      <div className="card" style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center", marginBottom: 14 }}>
        <b>State: {b?.state}</b>
        <button onClick={() => act("start")} disabled={!!running || b?.state === "EMERGENCY_STOPPED"}>Start Bot</button>
        <button className="secondary" onClick={() => act("pause")} disabled={b?.state !== "RUNNING"}>Pause Bot</button>
        <button className="secondary" onClick={() => act("resume")} disabled={b?.state !== "PAUSED"}>Resume Bot</button>
        <button className="warning" onClick={() => act("stop")} disabled={!running}>Stop Bot</button>
        <button className="emergency" onClick={() => act("emergency-stop")}>EMERGENCY STOP</button>
        {b?.state === "EMERGENCY_STOPPED" && <button className="secondary" onClick={() => act("clear-emergency")}>Clear emergency latch</button>}
        <button className="secondary" onClick={async () => { setPf(await api("/api/bot/preflight", { method: "POST" })); }}>Run preflight</button>
      </div>
      {b?.mode === "demo_orders" && !b?.demo_trading_enabled && <div className="alert warn">Demo order placement is not enabled. Enable it explicitly on the <Link href="/settings">Settings</Link> page, or use signals-only mode.</div>}
      <div className="grid g2">
        <Card title="Configuration (stop the bot to edit)">
          {cfg && <>
            <div className="row">
              <div><label>Symbols</label><input value={cfg.symbols} disabled={!!running} onChange={(e) => setCfg({ ...cfg, symbols: e.target.value })} /></div>
              <div><label>Interval</label><select value={cfg.interval} disabled={!!running} onChange={(e) => setCfg({ ...cfg, interval: e.target.value })}>{["1m", "3m", "5m", "15m", "30m", "1h"].map((i) => <option key={i}>{i}</option>)}</select></div>
              <div><label>Mode</label><select value={cfg.mode} disabled={!!running} onChange={(e) => setCfg({ ...cfg, mode: e.target.value })}><option value="signals_only">Signals only (forward test, no orders)</option><option value="demo_orders">Demo orders (Binance DEMO account)</option></select></div>
            </div>
            <div className="small" style={{ margin: "8px 0 4px" }}>Strategies</div>
            <div className="row">{(strategies.data?.strategies || []).map((s: any) => (
              <label key={s.key} style={{ flex: "0 0 auto" }}><input type="checkbox" style={{ width: "auto" }} disabled={!!running} checked={cfg.strategies.includes(s.key)}
                onChange={(e) => setCfg({ ...cfg, strategies: e.target.checked ? [...cfg.strategies, s.key] : cfg.strategies.filter((k: string) => k !== s.key) })} /> {s.key}</label>
            ))}</div>
            <div style={{ marginTop: 10 }}><button onClick={saveCfg} disabled={!!running}>Save configuration</button></div>
          </>}
        </Card>
        <Card title="Preflight checks">
          {(pf || b?.last_preflight) ? <><div className="small muted">{fmtSec((pf || b.last_preflight).ts)}</div><Checks checks={(pf || b.last_preflight).checks} /></> : <div className="muted">Run preflight to verify connection, permissions, account, market data, risk settings, strategies, symbols and position limits.</div>}
        </Card>
      </div>
      <Card title="Market data">
        <pre className="small mono" style={{ whiteSpace: "pre-wrap" }}>{JSON.stringify(b?.market, null, 1)}</pre>
      </Card>
      <Card title="Latest decisions (every closed bar)">
        {(b?.latest_signals || []).length === 0 && <div className="muted">No bars processed yet.</div>}
        {(b?.latest_signals || []).slice().reverse().map((s: any, i: number) => (
          <details key={i} open={i === 0} style={{ borderTop: "1px solid var(--border)", padding: "6px 0" }}>
            <summary>{fmtSec(s.ts)} · {s.symbol} · {s.decision}</summary>
            <Explain decision={s.explanation} />
          </details>
        ))}
      </Card>
    </div>
  );
}
