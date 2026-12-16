"use client";
import { ProfileBars } from "@/components/ProfileBars";
import { Card, ErrorBox, SymbolBar } from "@/components/ui";
import { fmt, useMarketSelection, usePoll } from "@/lib/api";

export default function MarketProfile() {
  const sel = useMarketSelection();
  const { data: d, error } = usePoll<any>(`/api/analysis?symbol=${sel.symbol}&interval=${sel.interval}&limit=1000`, 15000);
  const tpo = d?.tpo;
  const vp = d?.current_profile;
  return (
    <div>
      <h1>Market Profile</h1>
      <SymbolBar {...sel} intervals={["1m", "5m", "15m", "30m"]} />
      <ErrorBox error={error} />
      {tpo && !tpo.reliable && <div className="alert warn">{tpo.note} Use an interval ≤ the TPO period ({d?.session_config?.tpo_minutes} min).</div>}
      <div className="grid g2">
        <Card title="TPO profile — current session">
          {tpo && <>
            <div className="small" style={{ marginBottom: 6 }}>TPO POC {fmt(tpo.poc)} · VA {fmt(tpo.val)}–{fmt(tpo.vah)} · Excess high: {tpo.excess_high ? `${fmt(tpo.excess_high.from)}–${fmt(tpo.excess_high.to)}` : "none"} · Excess low: {tpo.excess_low ? `${fmt(tpo.excess_low.from)}–${fmt(tpo.excess_low.to)}` : "none"} · Poor high/low: {String(tpo.poor_high)}/{String(tpo.poor_low)} · Single prints: {tpo.single_prints.map((s: any) => `${fmt(s.from)}–${fmt(s.to)}`).join(", ") || "none"}</div>
            <ProfileBars rows={tpo.rows} poc={tpo.poc} vah={tpo.vah} val={tpo.val} valueKey="tpo" maxRows={90} />
          </>}
        </Card>
        <Card title="Volume profile — current session">
          {vp && <>
            <div className="small" style={{ marginBottom: 6 }}>POC {fmt(vp.poc)} · VAH {fmt(vp.vah)} · VAL {fmt(vp.val)} · {Math.round(vp.value_area_pct * 100)}% VA · <span className="warn">{vp.method}</span></div>
            <ProfileBars rows={vp.rows} poc={vp.poc} vah={vp.vah} val={vp.val} maxRows={90} />
          </>}
        </Card>
      </div>
    </div>
  );
}
