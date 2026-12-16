"use client";
import { useEffect, useRef } from "react";
import { CandlestickSeries, ColorType, createChart, createSeriesMarkers, HistogramSeries, LineSeries, type IChartApi, type UTCTimestamp } from "lightweight-charts";

type Overlay = { key: string; color: string; title: string; dashed?: boolean };
const DEFAULT_OVERLAYS: Overlay[] = [
  { key: "dpoc", color: "#f5a524", title: "dPOC" },
  { key: "dvah", color: "#4ea1ff", title: "dVAH", dashed: true },
  { key: "dval", color: "#4ea1ff", title: "dVAL", dashed: true },
  { key: "vwap", color: "#a78bfa", title: "VWAP" },
  { key: "prev_poc", color: "#ffb347", title: "prev POC", dashed: true },
  { key: "ib_high", color: "#5f6b85", title: "IBH" },
  { key: "ib_low", color: "#5f6b85", title: "IBL" },
];
const EVENT_STYLE: Record<string, [string, "aboveBar" | "belowBar", "arrowUp" | "arrowDown" | "circle", string]> = {
  failed_auction_high: ["#ef4f5f", "aboveBar", "arrowDown", "FA↑"], failed_auction_low: ["#26c281", "belowBar", "arrowUp", "FA↓"],
  reject_above_vah: ["#ef4f5f", "aboveBar", "circle", "rejVAH"], reject_below_val: ["#26c281", "belowBar", "circle", "rejVAL"],
  bear_div: ["#ef4f5f", "aboveBar", "arrowDown", "CVDdiv"], bull_div: ["#26c281", "belowBar", "arrowUp", "CVDdiv"],
  abs_bull_confirmed: ["#26c281", "belowBar", "arrowUp", "ABS"], abs_bear_confirmed: ["#ef4f5f", "aboveBar", "arrowDown", "ABS"],
  acceptance_above_vah: ["#4ea1ff", "belowBar", "circle", "acc↑"], acceptance_below_val: ["#4ea1ff", "aboveBar", "circle", "acc↓"],
};

export function PriceChart({ candles, overlays, events, levels, height = 440, showVolume = true, overlayKeys }: {
  candles: any[]; overlays?: any[]; events?: any[]; levels?: Record<string, number | null>; height?: number; showVolume?: boolean; overlayKeys?: string[];
}) {
  const ref = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  useEffect(() => {
    if (!ref.current || !candles?.length) return;
    const chart = createChart(ref.current, {
      height, layout: { background: { type: ColorType.Solid, color: "#121722" }, textColor: "#9aa7c0" },
      grid: { vertLines: { color: "#1b2232" }, horzLines: { color: "#1b2232" } },
      timeScale: { timeVisible: true, secondsVisible: false, borderColor: "#232b3d" }, rightPriceScale: { borderColor: "#232b3d" },
      autoSize: true,
    });
    chartRef.current = chart;
    const t = (ms: number) => Math.floor(ms / 1000) as UTCTimestamp;
    const cs = chart.addSeries(CandlestickSeries, { upColor: "#26c281", downColor: "#ef4f5f", wickUpColor: "#26c281", wickDownColor: "#ef4f5f", borderVisible: false });
    cs.setData(candles.map((c) => ({ time: t(c.open_time), open: c.open, high: c.high, low: c.low, close: c.close })));
    if (showVolume) {
      const vs = chart.addSeries(HistogramSeries, { priceScaleId: "vol", priceFormat: { type: "volume" } });
      chart.priceScale("vol").applyOptions({ scaleMargins: { top: 0.82, bottom: 0 } });
      vs.setData(candles.map((c) => ({ time: t(c.open_time), value: c.volume, color: (c.delta ?? 0) >= 0 ? "#26c28155" : "#ef4f5f55" })));
    }
    const ovs = DEFAULT_OVERLAYS.filter((o) => !overlayKeys || overlayKeys.includes(o.key));
    for (const o of ovs) {
      if (!overlays?.length || !(o.key in overlays[0])) continue;
      const ls = chart.addSeries(LineSeries, { color: o.color, lineWidth: 1, lineStyle: o.dashed ? 2 : 0, title: o.title, priceLineVisible: false, lastValueVisible: false });
      ls.setData(overlays.filter((r) => r[o.key] !== null && r[o.key] !== undefined).map((r) => ({ time: t(r.open_time), value: r[o.key] })));
    }
    if (levels) {
      for (const [k, v] of Object.entries(levels)) {
        if (typeof v === "number") cs.createPriceLine({ price: v, color: "#6b7a99", lineWidth: 1, lineStyle: 3, axisLabelVisible: true, title: k });
      }
    }
    if (events?.length) {
      const ms = events.filter((e) => EVENT_STYLE[e.event]).map((e) => {
        const [color, position, shape, text] = EVENT_STYLE[e.event];
        return { time: t(e.open_time), position, color, shape, text };
      }).sort((a, b) => (a.time as number) - (b.time as number));
      createSeriesMarkers(cs, ms);
    }
    chart.timeScale().fitContent();
    return () => { chart.remove(); chartRef.current = null; };
  }, [candles, overlays, events, levels, height, showVolume, overlayKeys]);
  return <div ref={ref} style={{ width: "100%", height }} />;
}

export function LineChart({ points, height = 220, color = "#4ea1ff", histogram = false }: { points: { time: number; value: number }[]; height?: number; color?: string; histogram?: boolean }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!ref.current || !points?.length) return;
    const chart = createChart(ref.current, {
      height, autoSize: true, layout: { background: { type: ColorType.Solid, color: "#121722" }, textColor: "#9aa7c0" },
      grid: { vertLines: { color: "#1b2232" }, horzLines: { color: "#1b2232" } }, timeScale: { timeVisible: true },
    });
    const data = points.map((p) => ({ time: Math.floor(p.time / 1000) as UTCTimestamp, value: p.value }));
    const dedup = data.filter((d, i) => i === 0 || d.time > data[i - 1].time);
    if (histogram) chart.addSeries(HistogramSeries, {}).setData(dedup.map((d) => ({ ...d, color: d.value >= 0 ? "#26c281" : "#ef4f5f" })));
    else chart.addSeries(LineSeries, { color, lineWidth: 2 }).setData(dedup);
    chart.timeScale().fitContent();
    return () => chart.remove();
  }, [points, height, color, histogram]);
  return <div ref={ref} style={{ width: "100%", height }} />;
}
