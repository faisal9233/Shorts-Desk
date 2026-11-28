"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

const LINKS = [
  ["/", "Overview"],
  ["/produce", "Produce"],
  ["/channels", "Channels"],
  ["/videos", "Videos"],
  ["/reports", "Reports"],
  ["/monitor", "Monitor"],
  ["/tools", "Tools"],
];

export function DeskNav() {
  const pathname = usePathname();
  return (
    <nav className="flex gap-1 overflow-x-auto px-4 pb-3 md:px-0">
      {LINKS.map(([href, label]) => {
        const active = href === "/" ? pathname === "/" : pathname.startsWith(href);
        return (
          <Link
            key={href}
            href={href}
            className={cn(
              "shrink-0 rounded-full px-3 py-1.5 text-sm",
              active ? "bg-accent text-black" : "text-muted hover:text-foreground",
            )}
          >
            {label}
          </Link>
        );
      })}
    </nav>
  );
}
