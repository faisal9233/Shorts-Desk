"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { api, usePoll } from "@/lib/api";

const LINKS: [string, string][] = [
  ["/", "Overview"], ["/connection", "Binance Connection"], ["/market", "Live Market"], ["/amt", "AMT Analysis"],
  ["/orderflow", "Order Flow"], ["/footprint", "Footprint Charts"], ["/profile", "Market Profile"],
  ["/lab", "Strategy Laboratory"], ["/backtest", "Backtesting"], ["/bot", "Automated Bot"],
  ["/positions", "Open Positions"], ["/trades", "Trade History"], ["/performance", "Performance Reports"],
  ["/risk", "Risk Management"], ["/settings", "Settings"], ["/logs", "System Logs"],
];

export function Nav() {
  const path = usePathname();
  if (path === "/login") {
    return <aside className="sidebar"><div className="brand">AMT OrderFlow Pro<small>Binance USDⓈ-M · DEMO only</small></div></aside>;
  }
  return (
    <aside className="sidebar">
      <div className="brand">AMT OrderFlow Pro<small>Binance USDⓈ-M · DEMO only</small></div>
      <nav className="nav">
        {LINKS.map(([href, label]) => (
          <Link key={href} href={href} className={path === href ? "active" : ""}>{label}</Link>
        ))}
      </nav>
    </aside>
  );
}

export function TopBar() {
  const path = usePathname();
  if (path === "/login") {
    return <div className="topbar"><span className="demo-badge" title="This build can only reach Binance demo endpoints">DEMO TRADING</span></div>;
  }
  return <SignedInTopBar />;
}

function SignedInTopBar() {
  const health = usePoll<any>("/api/health", 15000);
  const bot = usePoll<any>("/api/bot", 5000);
  const conn = usePoll<any>("/api/connection", 15000);
  const auth = usePoll<any>("/api/auth/status", 0);
  const st = bot.data?.state;
  const logout = async () => {
    await api("/api/auth/logout", { method: "POST" }).catch(() => undefined);
    window.location.replace("/login");
  };
  return (
    <>
    <div className="topbar">
      <span className="demo-badge" title="This build can only reach Binance demo endpoints">DEMO TRADING</span>
      <span className="small muted">{health.data ? health.data.rest_base : health.error ? "backend offline" : "…"}</span>
      <span className={`pill ${conn.data?.connected ? "ok" : "bad"}`}>{conn.data?.connected ? "Demo API connected" : "Not connected"}</span>
      <span className={`pill ${st === "RUNNING" ? "ok" : st === "EMERGENCY_STOPPED" ? "bad" : "amber"}`}>Bot: {st || "…"}</span>
      {bot.data?.degraded_reason && <span className="pill bad">DEGRADED: {bot.data.degraded_reason}</span>}
      {bot.data && <span className="pill">{bot.data.mode === "demo_orders" ? "Demo orders" : "Signals only"}</span>}
      {health.error && <span className="pill bad">API: {health.error}</span>}
      {auth.data?.auth_enabled && <button className="secondary" style={{ marginLeft: "auto" }} onClick={logout}>Log out</button>}
    </div>
    {health.data?.ephemeral_storage && (
      <div className="alert warn small">
        <b>Free hosting, temporary storage.</b> The server sleeps about 15 minutes after the last page view, and a sleep,
        restart or redeploy erases the database: saved demo keys, settings, signals and backtests. Re-enter the demo key
        after a restart. A sleeping server stops the bot; exchange-side stop-loss and take-profit orders stay on Binance.
      </div>
    )}
    </>
  );
}
