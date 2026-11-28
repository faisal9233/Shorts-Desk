import { cn } from "@/lib/utils";

export function Badge({ className, tone = "neutral", ...props }: React.ComponentProps<"span"> & { tone?: "neutral" | "good" | "bad" | "warn" }) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium",
        tone === "good" && "bg-[#243228] text-good",
        tone === "bad" && "bg-[#3a2420] text-bad",
        tone === "warn" && "bg-[#3a301c] text-accent",
        tone === "neutral" && "bg-[#2a261f] text-muted",
        className,
      )}
      {...props}
    />
  );
}
