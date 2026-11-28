import { cn } from "@/lib/utils";

export function Input({ className, ...props }: React.ComponentProps<"input">) {
  return (
    <input
      className={cn(
        "h-10 w-full rounded-xl border border-line bg-white px-3 text-sm text-foreground outline-none placeholder:text-[#8a847b] focus:border-foreground",
        className,
      )}
      {...props}
    />
  );
}
