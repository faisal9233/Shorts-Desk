"use client";
import { fmt, fmtTime } from "@/lib/api";

/** Renders WHY LONG? / WHY SHORT? / WHY NO TRADE? with the exact evidence the engine used. */
export function Explain({ decision, compact = false }: { decision: any; compact?: boolean }) {
  if (!decision) return <div className="muted">No decision yet.</div>;
  const action = decision.action;
  const tone = action === "LONG" ? "long" : action === "SHORT" ? "short" : "none";
  const chosen = decision.chosen;
  return (
    <div className="explain">
      <h3 className={tone}>{decision.headline} {decision.symbol ? <span className="muted small">{decision.symbol}</span> : null}</h3>
      <div className="small muted">Bar {fmtTime(decision.bar_time)} · regime <b>{decision.regime}</b></div>
      <ul className="small">{(decision.reasons || []).map((r: string, i: number) => <li key={i}>{r}</li>)}</ul>
      {chosen && (
        <div className="small mono">entry≈{fmt(chosen.entry_ref, 2)} · stop {fmt(chosen.stop, 2)} · target {fmt(chosen.take_profit, 2)} · R:R {fmt(chosen.risk_reward, 2)} · max hold {chosen.max_holding_bars} bars</div>
      )}
      {decision.risk && (
        <div className="small" style={{ marginTop: 6 }}>Risk engine: <span className={`pill ${decision.risk.approved ? "ok" : "bad"}`}>{decision.risk.approved ? "APPROVED" : "REJECTED"}</span>
          {decision.risk.size && <span className="mono"> qty {fmt(decision.risk.size.qty, 4)} · risk ${fmt(decision.risk.size.risk_amount, 2)}</span>}</div>
      )}
      {decision.execution && <div className="small mono">Execution: {JSON.stringify(decision.execution)}</div>}
      {!compact && (
        <details style={{ marginTop: 8 }}>
          <summary>Per-strategy evidence ({(decision.strategies || []).length})</summary>
          {(decision.strategies || []).map((s: any) => <StrategyDecision key={s.strategy} d={s} />)}
        </details>
      )}
    </div>
  );
}

export function StrategyDecision({ d }: { d: any }) {
  return (
    <div style={{ borderTop: "1px solid var(--border)", padding: "6px 0" }}>
      <div><b>{d.strategy}</b> → <span className={d.action === "LONG" ? "pos" : d.action === "SHORT" ? "neg" : "warn"}>{d.action}</span> <span className="muted small">{d.headline}</span></div>
      {d.conditions.map((c: any, i: number) => (
        <div key={i} className="cond"><span className={c.passed ? "pos" : "neg"}>{c.passed ? "✔" : "✘"}</span> <span className="k">[{c.kind}]</span> {c.name}: <span className="mono">{c.detail}</span></div>
      ))}
      <details><summary>evidence</summary><pre className="small mono" style={{ whiteSpace: "pre-wrap" }}>{JSON.stringify(d.evidence, null, 1)}</pre></details>
    </div>
  );
}
