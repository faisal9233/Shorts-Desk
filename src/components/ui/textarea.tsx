import { cn } from "@/lib/utils";

export function Textarea({ className, ...props }: React.ComponentProps<"textarea">) {
  return (
    <textarea
      className={cn(
        "min-h-28 w-full rounded-xl border border-line bg-[#14120e] px-3 py-2 text-sm outline-none placeholder:text-[#7d756a] focus:border-accent",
        className,
      )}
      {...props}
    />
  );
}
