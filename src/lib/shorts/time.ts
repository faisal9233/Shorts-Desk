const SGT = "Asia/Singapore";

export function sgtParts(now: Date) {
  const fmt = new Intl.DateTimeFormat("en-CA", {
    timeZone: SGT,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hourCycle: "h23",
  });
  const bag = Object.fromEntries(fmt.formatToParts(now).map((part) => [part.type, part.value]));
  return {
    year: Number(bag.year),
    month: Number(bag.month),
    day: Number(bag.day),
    hour: Number(bag.hour),
    minute: Number(bag.minute),
    second: Number(bag.second),
  };
}

/** Midnight at the start of the Singapore calendar day, as a UTC Date. */
export function startOfSgtDay(now: Date) {
  const parts = sgtParts(now);
  return new Date(Date.UTC(parts.year, parts.month - 1, parts.day, -8, 0, 0));
}

export function startOfSgtWeek(now: Date) {
  const start = startOfSgtDay(now);
  const weekday = new Intl.DateTimeFormat("en-US", { timeZone: SGT, weekday: "short" }).format(now);
  const index: Record<string, number> = { Mon: 0, Tue: 1, Wed: 2, Thu: 3, Fri: 4, Sat: 5, Sun: 6 };
  const delta = index[weekday] ?? 0;
  return new Date(start.getTime() - delta * 24 * 60 * 60 * 1000);
}

export function startOfSgtMonth(now: Date) {
  const parts = sgtParts(now);
  return new Date(Date.UTC(parts.year, parts.month - 1, 1, -8, 0, 0));
}

export function periodStart(range: "day" | "week" | "month", now: Date) {
  if (range === "day") return startOfSgtDay(now);
  if (range === "week") return startOfSgtWeek(now);
  return startOfSgtMonth(now);
}

export function formatSgt(iso: string) {
  const value = new Date(iso);
  if (Number.isNaN(value.getTime())) return iso;
  return (
    new Intl.DateTimeFormat("en-SG", {
      timeZone: SGT,
      dateStyle: "medium",
      timeStyle: "short",
    }).format(value) + " SGT"
  );
}

export function sgtDayKey(now: Date) {
  const parts = sgtParts(now);
  return `${parts.year}-${String(parts.month).padStart(2, "0")}-${String(parts.day).padStart(2, "0")}`;
}
