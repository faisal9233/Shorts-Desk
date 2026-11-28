import { cn } from "@/lib/utils";

export function Textarea({ className, ...props }: React.ComponentProps<"textarea">) {
  return (
    <textarea
      className={cn(
        "min-h-28 w-full rounded-xl border border-line bg-white px-3 py-2 text-sm text-foreground outline-none placeholder:text-[#8a847b] focus:border-foreground",
        className,
      )}
      {...props}
    />
  );
}
