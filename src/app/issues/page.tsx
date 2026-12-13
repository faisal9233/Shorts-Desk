import { DeskLocked } from "@/components/desk-locked";
import { PageHead } from "@/components/studio/bits";
import { ResolveIssue } from "@/components/studio/resolve-issue";
import { Badge } from "@/components/ui/badge";
import { pageDesk } from "@/lib/shorts/access";
import { AGENT_BY_ID } from "@/lib/studio/agents";
import { listIssues, type IssueArea } from "@/lib/studio/engine";
import { studioContext, withStudio } from "@/lib/studio/service";

export const dynamic = "force-dynamic";

const AREAS: Array<[IssueArea, string]> = [
  ["home", "Home"],
  ["social", "Social"],
  ["videos", "Videos"],
  ["topics", "Topics"],
  ["agents", "Agents"],
];

export default async function IssuesPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const all = withStudio((db) => {
    studioContext(db);
    return listIssues(db, "all");
  });
  const open = all.filter((issue) => !issue.resolvedAt);
  const fixed = all.filter((issue) => issue.resolvedAt).slice(0, 20);

  return (
    <div className="space-y-8">
      <PageHead title="Issues" detail="Everything that is not working, from every tab, so you can fix it later. Connection issues close by themselves once fixed." />
      {open.length === 0 ? <p className="rounded-2xl border border-line bg-white p-4 text-sm text-good">No open issues. Everything is working.</p> : null}
      {AREAS.map(([area, label]) => {
        const items = open.filter((issue) => issue.area === area);
        if (!items.length) return null;
        return (
          <section key={area} className="space-y-3">
            <h2 className="text-xl font-semibold">
              {label} <span className="text-base font-normal text-muted">({items.length})</span>
            </h2>
            <ul className="space-y-3">
              {items.map((issue) => (
                <li key={issue.id} className="flex flex-wrap items-start justify-between gap-3 rounded-2xl border border-line bg-white p-4">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <p className="font-medium">{issue.title}</p>
                      {issue.agent ? <Badge tone="warn">{AGENT_BY_ID.get(issue.agent)?.name}</Badge> : null}
                    </div>
                    <p className="mt-1 text-sm leading-6 text-muted">{issue.detail}</p>
                    <p className="mt-1 text-xs text-muted">Since {issue.createdAt.slice(0, 16).replace("T", " ")} UTC</p>
                  </div>
                  <ResolveIssue id={issue.id} />
                </li>
              ))}
            </ul>
          </section>
        );
      })}
      {fixed.length ? (
        <details className="rounded-2xl border border-line bg-white px-4 py-3">
          <summary className="cursor-pointer text-sm text-muted">Recently fixed ({fixed.length})</summary>
          <ul className="mt-3 space-y-1 text-sm">
            {fixed.map((issue) => (
              <li key={issue.id}>✔ {issue.title} <span className="text-muted">· fixed {issue.resolvedAt?.slice(0, 10)}</span></li>
            ))}
          </ul>
        </details>
      ) : null}
    </div>
  );
}
