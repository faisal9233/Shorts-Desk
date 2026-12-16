"use client";
import { useState } from "react";
import { api } from "@/lib/api";

function safeNext(): string {
  const n = new URLSearchParams(window.location.search).get("next") || "/";
  // Only same-site paths: never redirect to another origin after login.
  return n.startsWith("/") && !n.startsWith("//") && !n.startsWith("/login") ? n : "/";
}

export default function Login() {
  const [password, setPassword] = useState("");
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErr(null);
    try {
      await api("/api/auth/login", { method: "POST", json: { password } });
      setPassword("");
      window.location.replace(safeNext());
    } catch (e: any) {
      setErr(e.message || String(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div style={{ maxWidth: 420 }}>
      <h1>Sign in</h1>
      <div className="alert info small">
        This dashboard password is the <b>BAMT_ADMIN_PASSWORD</b> set on your server (on Render: Environment tab).
        It is <b>not</b> your Binance password. This app never asks for your Binance password or 2FA codes.
      </div>
      {err && <div className="alert error">{err}</div>}
      <form onSubmit={submit} className="card">
        <label className="small muted">Dashboard password</label>
        <input type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} autoFocus />
        <div style={{ marginTop: 12 }}><button type="submit" disabled={busy || !password}>{busy ? "Signing in…" : "Sign in"}</button></div>
      </form>
    </div>
  );
}
