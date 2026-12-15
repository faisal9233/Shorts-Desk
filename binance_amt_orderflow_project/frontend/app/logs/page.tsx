"use client";
import { useState } from "react";
import { Card, ErrorBox } from "@/components/ui";
import { fmtSec, usePoll } from "@/lib/api";

export default function Logs() {
  const [level, setLevel] = useState("");
  const logs = usePoll<any[]>(`/api/logs?limit=300${level ? `&level=${level}` : ""}`, 5000);
  const audit = usePoll<any[]>("/api/audit?limit=200", 10000);
  return (
    <div>
      <h1>System Logs</h1>
      <ErrorBox error={logs.error} />
      <div className="row" style={{ maxWidth: 300, marginBottom: 10 }}><div><label>Level</label><select value={level} onChange={(e) => setLevel(e.target.value)}>{["", "INFO", "WARNING", "ERROR", "CRITICAL"].map((l) => <option key={l} value={l}>{l || "all"}</option>)}</select></div></div>
      <div className="grid g2">
        <Card title="Application log (secrets redacted)">
          <div style={{ maxHeight: 600, overflowY: "auto" }}><table><tbody>{(logs.data || []).map((l: any) => (
            <tr key={l.id}><td className="small">{fmtSec(l.ts)}</td><td><span className={`pill ${l.level === "ERROR" || l.level === "CRITICAL" ? "bad" : l.level === "WARNING" ? "amber" : ""}`}>{l.level}</span></td><td className="small muted">{l.source}</td><td className="small mono">{l.message}</td></tr>
          ))}</tbody></table></div>
        </Card>
        <Card title="Audit trail">
          <div style={{ maxHeight: 600, overflowY: "auto" }}><table><tbody>{(audit.data || []).map((a: any) => (
            <tr key={a.id}><td className="small">{fmtSec(a.ts)}</td><td>{a.action}</td><td className="small muted">{a.actor}</td><td className="small mono" style={{ wordBreak: "break-all" }}>{a.detail}</td></tr>
          ))}</tbody></table></div>
        </Card>
      </div>
    </div>
  );
}
