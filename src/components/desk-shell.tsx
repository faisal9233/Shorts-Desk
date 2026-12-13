import Link from "next/link";
import { DeskNav } from "./desk-nav";

export function DeskShell({
  children,
  ephemeral = false,
}: {
  children: React.ReactNode;
  viewerName?: string;
  ephemeral?: boolean;
}) {
  return (
    <div className="min-h-screen">
      <header className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-x-4 gap-y-2 px-5 py-4">
          <Link href="/" className="text-lg font-semibold tracking-tight">
            Shorts Desk
          </Link>
          <DeskNav />
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-5 py-10">
        {ephemeral ? (
          <p className="mb-8 text-center text-sm leading-6 text-muted">
            This hosted copy can lose videos when Render restarts. The laptop keeps the finished files.
          </p>
        ) : null}
        {children}
      </main>
    </div>
  );
}
