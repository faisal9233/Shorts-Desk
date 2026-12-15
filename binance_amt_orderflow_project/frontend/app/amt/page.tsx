"use client";
import { PriceChart } from "@/components/PriceChart";
import { Card, ErrorBox, KV, SymbolBar } from "@/components/ui";
import { fmt, fmtTime, useMarketSelection, usePoll } from "@/lib/api";

const LEVEL_KEYS = ["prev_poc", "prev_vah", "prev_val", "pdh", "pdl", "pwh", "pwl"];

export default function AMT() {
  const sel = useMarketSelection();
  const { data: d, error } = usePoll<any>(`/api/analysis?symbol=${sel.symbol}&interval=${sel.interval}&limit=1000`, 15000);
  const lv = d?.levels || {};
  const chartLevels = d ? Object.fromEntries(LEVEL_KEYS.map((k) => [k, lv[k]])) : undefined;
  return (
    <div>
      <h1>AMT Analysis</h1>
      <SymbolBar {...sel} />
      <ErrorBox error={error} />
      {d && <div className="alert info small">Session: <b>{d.session_config.name}</b> ({d.session_config.timezone} {d.session_config.start}, {d.session_config.duration_minutes} min, IB {d.session_config.ib_minutes} min). Volume-at-price from candles is an <b>estimate</b> (volume spread evenly over each bar&apos;s range). Calculation methods: docs/AMT_CALCULATIONS.md.</div>}
      <Card title="Price with developing POC / VA, VWAP, IB and prior-session levels">
        {d && <PriceChart candles={d.candles} overlays={d.overlays} events={d.events} levels={chartLevels} height={480} />}
      </Card>
      <div className="grid g3" style={{ marginTop: 14 }}>
        <Card title="Current auction state">
          <table><tbody>
            <tr><td className="muted">Auction state</td><td><b>{lv.auction_state}</b></td></tr>
            <tr><td className="muted">VA migration vs previous</td><td>{lv.va_migration}</td></tr>
            <tr><td className="muted">VA overlap</td><td className="mono">{fmt(lv.va_overlap, 2)}</td></tr>
            <tr><td className="muted">Acceptance above VAH / below VAL</td><td>{String(lv.accept_above_vah)} / {String(lv.accept_below_val)}</td></tr>
            <tr><td className="muted">Regime</td><td><b>{d?.regime?.regime}</b> <span className="small muted">{d?.regime?.flags?.join(", ")}</span></td></tr>
          </tbody></table>
        </Card>
        <Card title="Levels"><KV data={lv} keys={["dpoc", "dvah", "dval", "vwap", "s_high", "s_low", "ib_high", "ib_low", "ib_complete", ...LEVEL_KEYS, "prev_high", "prev_low"]} /></Card>
        <Card title="Recent AMT events">
          <table><tbody>{(d?.events || []).slice(-25).reverse().map((e: any, i: number) => <tr key={i}><td className="small">{fmtTime(e.open_time)}</td><td>{e.event}</td><td className="num">{fmt(e.price)}</td></tr>)}</tbody></table>
        </Card>
      </div>
      <Card title="Session history (balance / imbalance, migration, excess)">
        <div className="table-wrap"><table>
          <thead><tr><th>Session</th><th>Done</th><th className="num">High</th><th className="num">Low</th><th className="num">IBH</th><th className="num">IBL</th><th className="num">VAH</th><th className="num">POC</th><th className="num">VAL</th><th>Migration</th><th>Type</th><th>Excess H/L</th><th>Poor H/L</th><th>Single prints</th></tr></thead>
          <tbody>{(d?.sessions || []).slice().reverse().map((s: any) => (
            <tr key={s.session_start}><td>{s.local_date}</td><td>{s.complete ? "✔" : "…"}</td><td className="num">{fmt(s.high)}</td><td className="num">{fmt(s.low)}</td>
              <td className="num">{fmt(s.ib_high)}</td><td className="num">{fmt(s.ib_low)}</td><td className="num">{fmt(s.vah)}</td><td className="num">{fmt(s.poc)}</td><td className="num">{fmt(s.val)}</td>
              <td>{s.va_migration || "—"}</td><td>{s.auction_type || "—"}</td><td>{s.tpo.excess_high ? "H " : ""}{s.tpo.excess_low ? "L" : ""}</td>
              <td>{s.tpo.poor_high ? "H " : ""}{s.tpo.poor_low ? "L" : ""}</td><td className="small">{s.tpo.single_prints?.length || 0}{!s.tpo.reliable && <span className="warn"> (TPO unreliable)</span>}</td></tr>
          ))}</tbody></table></div>
      </Card>
    </div>
  );
}
