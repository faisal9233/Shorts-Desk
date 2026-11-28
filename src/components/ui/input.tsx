import { cn } from "@/lib/utils";

export function Input({ className, ...props }: React.ComponentProps<"input">) {
  return (
    <input
      className={cn(
        "h-10 w-full rounded-xl border border-line bg-[#14120e] px-3 text-sm outline-none placeholder:text-[#7d756a] focus:border-accent",
        className,
      )}
      {...props}
    />
  );
}
