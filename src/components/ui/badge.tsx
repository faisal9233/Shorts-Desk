import { cn } from "@/lib/utils";

export function Badge({ className, tone = "neutral", ...props }: React.ComponentProps<"span"> & { tone?: "neutral" | "good" | "bad" | "warn" }) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium",
        tone === "good" && "bg-[#e7f6ee] text-good",
        tone === "bad" && "bg-[#fdecea] text-bad",
        tone === "warn" && "bg-[#fff6e8] text-[#9a6700]",
        tone === "neutral" && "bg-[#f1efe9] text-muted",
        className,
      )}
      {...props}
    />
  );
}
