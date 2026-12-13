import { Badge } from "@/components/ui/badge";
import { STATUS_LABEL, type StepStatus } from "@/lib/studio/agents";
import { cn } from "@/lib/utils";

export function PageHead({ title, detail }: { title: string; detail: string }) {
  return (
    <div>
      <h1 className="text-3xl font-semibold tracking-tight">{title}</h1>
      <p className="mt-2 text-sm leading-6 text-muted">{detail}</p>
    </div>
  );
}

export function Stat({ label, value, note, tone }: { label: string; value: number | string; note?: string; tone?: "good" | "warn" | "bad" }) {
  return (
    <div className="rounded-2xl border border-line bg-white p-4">
      <p className="text-xs uppercase tracking-[0.14em] text-muted">{label}</p>
      <p className={cn("mt-1 text-3xl font-semibold tabular-nums", tone === "good" && "text-good", tone === "bad" && "text-bad", tone === "warn" && "text-[#9a6700]")}>{value}</p>
      {note ? <p className="mt-1 text-xs text-muted">{note}</p> : null}
    </div>
  );
}

export function ProgressBar({ percent }: { percent: number }) {
  const value = Math.max(0, Math.min(100, percent));
  return (
    <div className="h-3 w-full overflow-hidden rounded-full bg-[#ece8e0]" role="progressbar" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100}>
      <div className="h-full rounded-full bg-good transition-all" style={{ width: `${value}%` }} />
    </div>
  );
}

export function StepBadge({ status }: { status: StepStatus | "idle" }) {
  const tone = status === "done" ? "good" : status === "failed" ? "bad" : status === "blocked" || status === "active" ? "warn" : "neutral";
  return <Badge tone={tone}>{STATUS_LABEL[status]}</Badge>;
}

export function minutesText(minutes: number) {
  if (minutes <= 0) return "0 min";
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return h ? `${h} h ${m} min` : `${m} min`;
}
