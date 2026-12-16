"use client";
import { useState } from "react";
import { Card, ErrorBox, KV } from "@/components/ui";
import { api, fmtSec, usePoll } from "@/lib/api";

export default function Connection() {
  const status = usePoll<any>("/api/connection", 10000);
  const events = usePoll<any[]>("/api/connection/events?limit=20", 15000);
  const [key, setKey] = useState("");
  const [secret, setSecret] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const s = status.data;

  async function save(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setErr(null); setMsg(null);
    try {
      await api("/api/connection/credentials", { method: "POST", json: { api_key: key, api_secret: secret } });
      setMsg("Verified against Binance DEMO and stored encrypted. The secret is never sent back to the browser.");
    } catch (e: any) { setErr(e.message); }
    finally { setKey(""); setSecret(""); setBusy(false); status.reload(); events.reload(); }
  }
  async function verify() {
    setBusy(true); setErr(null);
    try { await api("/api/connection/verify", { method: "POST" }); setMsg("Connection verified."); } catch (e: any) { setErr(e.message); }
    setBusy(false); status.reload();
  }
  async function remove() {
    if (!confirm("Disconnect and permanently delete the stored demo credentials?")) return;
    try { await api("/api/connection", { method: "DELETE" }); setMsg("Disconnected; credentials deleted."); } catch (e: any) { setErr(e.message); }
    status.reload(); events.reload();
  }
  const acct = s?.last_verified;
  return (
    <div>
      <h1>Binance Connection</h1>
      <div className="alert warn">
        <b>DEMO ONLY.</b> Create keys at Binance <b>Demo Trading</b> (USDⓈ-M Futures demo), not on your live account. Enable trading permission only —
        never withdrawals. This app never asks for your Binance password or 2FA codes, and live keys are rejected because they do not authenticate on
        <span className="mono"> demo-fapi.binance.com</span>.
      </div>
      <ErrorBox error={err || status.error} />
      {msg && <div className="alert info">{msg}</div>}
      <div className="grid g2">
        <Card title="Demo API credentials">
          <form onSubmit={save} autoComplete="off">
            <div style={{ marginBottom: 10 }}><label>API Key</label><input value={key} onChange={(e) => setKey(e.target.value)} autoComplete="off" spellCheck={false} /></div>
            <div style={{ marginBottom: 10 }}><label>API Secret (sent once, encrypted at rest with AES-256-GCM, never shown again)</label>
              <input type="password" value={secret} onChange={(e) => setSecret(e.target.value)} autoComplete="new-password" spellCheck={false} /></div>
            <div className="row">
              <button disabled={busy || !key || !secret} type="submit">Verify & save</button>
              <button type="button" className="secondary" disabled={busy || !s?.credentials_saved} onClick={verify}>Re-verify</button>
              <button type="button" className="danger" disabled={busy || !s?.credentials_saved} onClick={remove}>Disconnect & delete</button>
            </div>
          </form>
          <p className="small muted">Credentials are kept in React state only until submitted, then cleared. Nothing is written to browser storage.</p>
        </Card>
        <Card title="Status">
          <table><tbody>
            <tr><td className="muted">Environment</td><td><span className="demo-badge">{s?.environment || "DEMO"}</span></td></tr>
            <tr><td className="muted">REST</td><td className="mono small">{s?.rest_base}</td></tr>
            <tr><td className="muted">WebSocket</td><td className="mono small">{s?.ws_base}</td></tr>
            <tr><td className="muted">Saved key</td><td className="mono">{s?.api_key_masked || "—"}</td></tr>
            <tr><td className="muted">Verified</td><td>{s?.connected ? <span className="pill ok">yes</span> : <span className="pill bad">no</span>} {fmtSec(s?.verified_at)}</td></tr>
            <tr><td className="muted">Clock offset</td><td className="mono">{s?.time_offset_ms ?? "—"} ms</td></tr>
            <tr><td className="muted">Consecutive API failures</td><td className="mono">{s?.consecutive_api_failures}</td></tr>
            <tr><td className="muted">Request weight (1m)</td><td className="mono">{s?.used_weight_1m ?? "—"}</td></tr>
            {s?.last_error && <tr><td className="muted">Last error</td><td className="neg small">{s.last_error}</td></tr>}
          </tbody></table>
        </Card>
      </div>
      <div className="grid g2" style={{ marginTop: 14 }}>
        <Card title="Demo account (last verification)"><KV data={acct} /></Card>
        <Card title="Connection events">
          <table><tbody>{(events.data || []).map((e: any) => <tr key={e.id}><td className="small">{fmtSec(e.ts)}</td><td>{e.event}</td><td className="small muted">{e.detail}</td></tr>)}</tbody></table>
        </Card>
      </div>
    </div>
  );
}
