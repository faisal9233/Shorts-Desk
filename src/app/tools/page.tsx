import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { toolHealth } from "@/lib/shorts/system";
import { TOOL_INVENTORY } from "@/lib/shorts/tools";
import { workerLink } from "@/lib/shorts/worker-link";

export default async function ToolsPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const worker = workerLink(desk.store.setting("worker_last_seen") || null);
  const localTools = toolHealth();
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Free tool inventory</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted">
          The selected set is small on purpose. Heavy models stay uninstalled until the Windows laptop&apos;s GPU and free disk are known.
        </p>
      </div>
      <Card>
        <CardTitle>Local worker</CardTitle>
        <CardDescription>
          {worker.state === "online" ? "Connected." : "Not connected."} {worker.detail} FFmpeg on the worker is{" "}
          {desk.store.setting("worker_ffmpeg") === "true" ? "reported installed" : "not reported"}. ffprobe is{" "}
          {desk.store.setting("worker_ffprobe") === "true" ? "reported installed" : "not reported"}. Piper Lessac is{" "}
          {desk.store.setting("worker_piper") === "true" ? "reported installed" : "not reported"}. Blender 5.3 is{" "}
          {desk.store.setting("worker_blender") === "true" ? `reported at ${desk.store.setting("worker_blender_path") || "the laptop"}` : "not reported"}.{" "}
          {desk.store.setting("worker_piper_detail") || "Narration uses the free en_US-lessac-medium female voice."} On this host, FFmpeg is{" "}
          {localTools.find((tool) => tool.name === "FFmpeg")?.installed ? "installed" : "not installed"}.
        </CardDescription>
      </Card>
      <div className="grid gap-4">
        {TOOL_INVENTORY.map((tool) => (
          <Card key={tool.name}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <CardTitle>{tool.name}</CardTitle>
              <Badge tone={tool.selected ? "warn" : "neutral"}>{tool.selected ? "Selected" : "Not selected"}</Badge>
            </div>
            <CardDescription>{tool.role}</CardDescription>
            <dl className="mt-4 grid gap-3 text-sm md:grid-cols-2">
              <Field label="Project" value={tool.url} href={tool.url} />
              <Field label="License" value={tool.license} />
              <Field label="Commercial use" value={tool.commercial} />
              <Field label="Install" value={tool.requirements} />
              <Field label="Hardware" value={tool.hardware} />
              <Field label="Status" value={tool.status} />
              <Field label="Agents" value={tool.agentUse} />
            </dl>
          </Card>
        ))}
      </div>
    </div>
  );
}

function Field({ label, value, href }: { label: string; value: string; href?: string }) {
  return (
    <div className="md:col-span-2">
      <dt className="text-xs uppercase tracking-[0.14em] text-muted">{label}</dt>
      <dd className="mt-1 leading-6">
        {href ? (
          <a className="text-accent" href={href}>
            {value}
          </a>
        ) : (
          value
        )}
      </dd>
    </div>
  );
}
