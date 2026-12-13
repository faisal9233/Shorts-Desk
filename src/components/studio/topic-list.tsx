"use client";

import { useMemo, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

export type TopicRow = { no: number; title: string; category: string; status: "done" | "in_progress" | "pending"; completedAt: string | null };

const FILTERS = [
  ["all", "All"],
  ["done", "Completed"],
  ["pending", "Pending"],
] as const;

export function TopicList({ rows }: { rows: TopicRow[] }) {
  const [filter, setFilter] = useState<(typeof FILTERS)[number][0]>("all");
  const [query, setQuery] = useState("");
  const shown = useMemo(() => {
    const q = query.trim().toLowerCase();
    return rows.filter((row) => {
      if (filter === "done" && row.status !== "done") return false;
      if (filter === "pending" && row.status === "done") return false;
      return !q || row.title.toLowerCase().includes(q) || row.category.toLowerCase().includes(q) || String(row.no) === q;
    });
  }, [rows, filter, query]);

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        {FILTERS.map(([key, label]) => (
          <button
            key={key}
            onClick={() => setFilter(key)}
            className={cn("rounded-full px-3 py-1.5 text-sm", filter === key ? "bg-foreground text-white" : "border border-line bg-white text-muted")}
          >
            {label}
          </button>
        ))}
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Search a topic or category"
          className="ml-auto h-9 w-full rounded-full border border-line bg-white px-4 text-sm sm:w-64"
        />
      </div>
      <p className="text-xs text-muted">{shown.length} topics shown</p>
      <ul className="divide-y divide-line rounded-2xl border border-line bg-white">
        {shown.slice(0, 400).map((row) => (
          <li key={row.no} className="flex items-center justify-between gap-3 px-4 py-2.5 text-sm">
            <div className="min-w-0">
              <p className="truncate">
                <span className="mr-2 tabular-nums text-muted">#{row.no}</span>
                <span className={cn(row.status === "done" && "font-medium")}>{row.title}</span>
              </p>
              <p className="text-xs text-muted">
                {row.category}
                {row.completedAt ? ` · completed ${row.completedAt.slice(0, 10)}` : ""}
              </p>
            </div>
            <Badge tone={row.status === "done" ? "good" : row.status === "in_progress" ? "warn" : "neutral"}>
              {row.status === "done" ? "Completed" : row.status === "in_progress" ? "Today" : "Pending"}
            </Badge>
          </li>
        ))}
      </ul>
      {shown.length > 400 ? <p className="text-xs text-muted">Showing the first 400. Search to find the rest.</p> : null}
    </div>
  );
}
