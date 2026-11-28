import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { TOOL_INVENTORY } from "@/lib/shorts/tools";

export default async function ToolsPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Free tool inventory</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted">
          The selected set is small on purpose. Heavy models stay uninstalled until the Windows laptop&apos;s GPU and free disk are known.
        </p>
      </div>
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
