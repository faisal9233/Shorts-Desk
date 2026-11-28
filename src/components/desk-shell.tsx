import { DeskNav } from "./desk-nav";

export function DeskShell({
  children,
  viewerName,
  ephemeral = false,
}: {
  children: React.ReactNode;
  viewerName?: string;
  ephemeral?: boolean;
}) {
  return (
    <div className="min-h-screen">
      <header className="border-b border-line">
        <div className="mx-auto flex max-w-6xl flex-col gap-4 px-4 py-5 md:px-6">
          <div className="flex flex-wrap items-end justify-between gap-3">
            <div>
              <p className="text-xs uppercase tracking-[0.22em] text-accent">Local pilot · RM 0</p>
              <p className="mt-1 text-2xl font-semibold tracking-tight">Shorts Desk</p>
            </div>
            <p className="max-w-sm text-sm leading-6 text-muted">
              {viewerName ? `${viewerName} · ` : ""}One channel, three Shorts a day. Uploads stay locked until you connect YouTube yourself.
            </p>
          </div>
          <DeskNav />
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8 md:px-6">
        {ephemeral ? (
          <p className="mb-6 rounded-xl border border-line px-4 py-3 text-sm leading-6 text-muted">
            This hosted copy uses ephemeral storage. Render can sleep, and a restart can drop the copy kept here. The laptop holds the durable database and video files. A job stays pending while the laptop is offline. If this service restarts before the worker checks in, queue the job again.
          </p>
        ) : null}
        {children}
      </main>
      <footer className="mx-auto max-w-6xl px-4 pb-10 text-xs leading-5 text-muted md:px-6">
        Automated checks do not guarantee YouTube approval, copyright clearance, or monetization. The laptop must stay on for a scheduled local run.
      </footer>
    </div>
  );
}
