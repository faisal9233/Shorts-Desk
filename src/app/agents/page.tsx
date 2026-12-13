import { DeskLocked } from "@/components/desk-locked";
import { PageHead, StepBadge } from "@/components/studio/bits";
import { pageDesk } from "@/lib/shorts/access";
import { AGENTS, type StepStatus } from "@/lib/studio/agents";
import { dayKey, runForDay, stepsOf } from "@/lib/studio/engine";
import { studioContext, withStudio } from "@/lib/studio/service";

export const dynamic = "force-dynamic";

const PLACE = { desk: "Website", laptop: "Laptop", platform: "Upload" } as const;

export default async function AgentsPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const data = withStudio((db) => {
    studioContext(db);
    const run = runForDay(db, dayKey(new Date()));
    return { run, steps: run ? stepsOf(db, run.id) : [] };
  });
  const byAgent = new Map(data.steps.map((step) => [step.agent, step]));
  const active = data.steps.filter((step) => step.status === "active").length;
  const done = data.steps.filter((step) => step.status === "done").length;

  return (
    <div className="space-y-8">
      <PageHead
        title="Agents"
        detail="The Head Agent gives every agent its task, collects their reports and writes the daily report on Home."
      />
      <p className="text-sm text-muted">
        {data.run ? `Today: ${done} of ${AGENTS.length} agents finished, ${active} working now.` : "Today's work has not started. All agents are idle."}
      </p>
      <ul className="grid gap-3 sm:grid-cols-2">
        {AGENTS.map((agent) => {
          const step = byAgent.get(agent.id);
          const status: StepStatus | "idle" = step?.status || "idle";
          return (
            <li key={agent.id} className={agent.id === "head" ? "rounded-3xl border-2 border-foreground bg-white p-5 sm:col-span-2" : "rounded-3xl border border-line bg-white p-5"}>
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="font-semibold">{agent.name}</p>
                  <p className="text-xs text-muted">
                    {PLACE[agent.place]} · about {agent.minutes} min
                  </p>
                </div>
                <StepBadge status={status} />
              </div>
              <p className="mt-2 text-sm leading-6 text-muted">{agent.role}</p>
              {step?.message ? <p className="mt-2 text-sm">Report: {step.message}</p> : null}
              {step?.finishedAt ? <p className="mt-1 text-xs text-muted">Finished {new Date(step.finishedAt).toLocaleTimeString("en-GB", { timeZone: "Asia/Karachi", hour: "2-digit", minute: "2-digit" })}</p> : null}
            </li>
          );
        })}
      </ul>
    </div>
  );
}
