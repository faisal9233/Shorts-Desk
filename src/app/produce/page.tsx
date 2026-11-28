import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { ProduceForm, TopicQueueForm } from "@/components/produce-form";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { dashboardMode } from "@/lib/shorts/session";

export default async function ProducePage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const store = desk.store;
  const channels = store.listChannels();
  const pilot = channels.find((channel) => channel.activation === "pilot");
  const used = pilot ? store.slotsUsed(pilot.id) : 0;
  const queueOnly = dashboardMode();

  return (
    <div className="grid gap-6 lg:grid-cols-[1.3fr_0.7fr]">
      <Card>
        <CardTitle>Render one Short</CardTitle>
        <CardDescription>
          {queueOnly
            ? "The hosted desk queues the note. The laptop worker renders the 1080×1920 file when it is online."
            : pilot
              ? `${pilot.name} has used ${used} of ${pilot.dailyTarget} slots in this Singapore day.`
              : "Add a pilot channel before rendering."}
        </CardDescription>
        <div className="mt-5">
          <ProduceForm
            queueOnly={queueOnly}
            channels={channels.map((channel) => ({ id: channel.id, name: channel.name, activation: channel.activation }))}
          />
        </div>
      </Card>
      <Card>
        <CardTitle>Queue for later</CardTitle>
        <CardDescription>The scheduler renders the next queued note only when you run it, or when Windows Task Scheduler calls the worker. It does not invent a topic.</CardDescription>
        <div className="mt-5">
          <TopicQueueForm channelId={pilot?.id || ""} />
        </div>
      </Card>
    </div>
  );
}
