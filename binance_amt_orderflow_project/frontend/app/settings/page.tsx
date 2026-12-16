"use client";
import { useEffect, useState } from "react";
import { Card, ErrorBox } from "@/components/ui";
import { api, usePoll } from "@/lib/api";

export default function Settings() {
  const s = usePoll<any>("/api/settings", 0);
  const [sess, setSess] = useState<any>(null);
  const [phrase, setPhrase] = useState("");
  const [feat, setFeat] = useState("");
  const [err, setErr] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  useEffect(() => { if (s.data && !sess) { setSess(s.data.session); setFeat(JSON.stringify({ amt: s.data.feature_config.amt, absorption: s.data.feature_config.absorption, orderflow: s.data.feature_config.orderflow, regime: s.data.feature_config.regime }, null, 2)); } }, [s.data, sess]);
  async function saveSession() {
    setErr(null);
    try { await api("/api/settings/session", { method: "PUT", json: sess }); setMsg("Session saved."); s.reload(); } catch (e: any) { setErr(e.message); }
  }
  async function saveFeatures() {
    setErr(null);
    try { await api("/api/settings/features", { method: "PUT", json: JSON.parse(feat) }); setMsg("Analytics parameters saved."); } catch (e: any) { setErr(e.message); }
  }
  async function demoTrading(enabled: boolean) {
    setErr(null);
    try { await api("/api/settings/demo-trading", { method: "POST", json: { enabled, confirm: phrase } }); setPhrase(""); setMsg(enabled ? "Demo order placement ENABLED." : "Demo order placement disabled."); s.reload(); }
    catch (e: any) { setErr(e.message); }
  }
  return (
    <div>
      <h1>Settings</h1>
      <ErrorBox error={err || s.error} />
      {msg && <div className="alert info">{msg}</div>}
      <div className="grid g2">
        <Card title="Demo trading permission">
          <p>Environment: <span className="demo-badge">DEMO ONLY</span> <span className="mono small">{s.data?.rest_base}</span></p>
          <p className="small">The bot may place orders on your Binance <b>demo</b> account only after you enable it here. There is no live-trading mode in this build.</p>
          <p>Status: {s.data?.demo_trading_enabled ? <span className="pill ok">ENABLED</span> : <span className="pill bad">disabled</span>}</p>
          {!s.data?.demo_trading_enabled ? <>
            <label>Type “{s.data?.confirm_phrase}” to enable</label>
            <div className="row"><input value={phrase} onChange={(e) => setPhrase(e.target.value)} /><button onClick={() => demoTrading(true)}>Enable demo trading</button></div>
          </> : <button className="danger" onClick={() => demoTrading(false)}>Disable demo trading</button>}
        </Card>
        <Card title="Trading session (for AMT calculations)">
          <div className="row" style={{ marginBottom: 8 }}>
            <div><label>Preset</label><select onChange={(e) => e.target.value && setSess(s.data.session_presets[e.target.value])} defaultValue=""><option value="">— choose —</option>{Object.entries(s.data?.session_presets || {}).map(([k, v]: any) => <option key={k} value={k}>{v.name}</option>)}</select></div>
          </div>
          {sess && <div className="grid g3">
            {["name", "timezone", "start"].map((k) => <div key={k}><label>{k}{k === "timezone" ? " (IANA, e.g. UTC, Asia/Kuala_Lumpur)" : k === "start" ? " (HH:MM local)" : ""}</label><input value={sess[k]} onChange={(e) => setSess({ ...sess, [k]: e.target.value })} /></div>)}
            {["duration_minutes", "ib_minutes", "tpo_minutes", "value_area_pct"].map((k) => <div key={k}><label>{k}</label><input type="number" step="any" value={sess[k]} onChange={(e) => setSess({ ...sess, [k]: Number(e.target.value) })} /></div>)}
          </div>}
          <div style={{ marginTop: 10 }}><button onClick={saveSession}>Save session</button></div>
        </Card>
      </div>
      <Card title="Analytics parameters (AMT, order flow, absorption weights, regime thresholds)">
        <textarea rows={22} value={feat} onChange={(e) => setFeat(e.target.value)} />
        <div style={{ marginTop: 8 }}><button onClick={saveFeatures}>Save parameters</button></div>
      </Card>
    </div>
  );
}
