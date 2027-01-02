import Link from "next/link";
import { DeskLocked } from "@/components/desk-locked";
import { PageHead } from "@/components/studio/bits";
import { FacebookControls } from "@/components/studio/facebook-controls";
import { Badge } from "@/components/ui/badge";
import { pageDesk } from "@/lib/shorts/access";
import { INSTALLER_VERSION } from "@/lib/shorts/installer";
import { ArmForm } from "@/components/video-actions";
import { FACEBOOK_CALLBACK_PATH } from "@/lib/studio/facebook";
import { studioContext, withStudio } from "@/lib/studio/service";
import { getStore } from "@/lib/shorts/runtime";
import { WHY_ENV, readWhySocial } from "@/lib/why/channel";
import { readFacebook, whyFacebookPage } from "@/lib/studio/facebook";

export const dynamic = "force-dynamic";

const FACEBOOK_NOTES: Record<string, string> = {
  connected: "Facebook is connected. The Page token is stored encrypted, and the laptop keeps a backup copy.",
  missing: "Facebook needs META_APP_ID and META_APP_SECRET on Render first. See the steps below.",
  cancelled: "Facebook stopped the connection. Nothing was stored. The reason is shown below.",
  nopage: "Facebook did not share any Page. Create the Page first, then connect again and tick the Page.",
  error: "Facebook did not finish connecting. Nothing was stored. The reason is shown below.",
};

const linkClass = "inline-flex rounded-full bg-foreground px-4 py-2 text-sm text-white hover:opacity-90";

export default async function SocialPage({ searchParams }: { searchParams: Promise<{ facebook?: string; youtube?: string; studio?: string }> }) {
  const query = await searchParams;
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const { social, worker, setup } = withStudio((db) => studioContext(db));
  const youtube = social.find((item) => item.platform === "youtube")!;
  const facebook = social.find((item) => item.platform === "facebook")!;
  const note = query.facebook ? FACEBOOK_NOTES[query.facebook] : "";
  const store = getStore();
  const why = readWhySocial(store);
  const whyPage = whyFacebookPage(store);
  const sharedPages = readFacebook(store)?.pages || [];
  const connectNote = (() => {
    try {
      return JSON.parse(store.setting("youtube_connect_note") || "null") as { at: string; ok: boolean; message: string } | null;
    } catch {
      return null;
    }
  })();

  return (
    <div className="space-y-8">
      <PageHead title="Social" detail="Connect YouTube and Facebook once. After that, every finished video is published by itself." />
      {note ? <p className="rounded-2xl border border-line bg-white p-4 text-sm">{note}</p> : null}
      {query.youtube && connectNote ? (
        <p className={`rounded-2xl border bg-white p-4 text-sm ${connectNote.ok ? "border-line" : "border-bad"}`}>
          <span className={`font-medium ${connectNote.ok ? "" : "text-bad"}`}>YouTube: </span>
          {connectNote.message}
        </p>
      ) : null}
      {setup.facebookAttempt && !setup.facebookAttempt.ok && !facebook.connected ? (
        <p className="rounded-2xl border border-bad bg-white p-4 text-sm">
          <span className="font-medium text-bad">Last Facebook connect ({setup.facebookAttempt.at.slice(0, 16).replace("T", " ")} UTC): </span>
          {setup.facebookAttempt.message}
        </p>
      ) : null}
      {facebook.connected && worker.label !== "Running" ? (
        <p className="rounded-2xl border border-line bg-[#fff6e8] p-4 text-sm">
          Facebook is connected, but the laptop worker is {worker.label.toLowerCase()}. Render&apos;s free server forgets everything when it sleeps, so turn the laptop worker on once: it keeps a backup copy and brings the connection back after a restart.
        </p>
      ) : null}
      {(!youtube.connected || !facebook.connected) && worker.label !== "Running" ? (
        <p className="rounded-2xl border border-line bg-[#eef6ff] p-4 text-sm">
          Connected before and now it says Not connected? You do not need to connect again. Refreshing this page never disconnects anything; Render&apos;s free server only forgets after a restart. Turn the laptop on with the worker running: within a minute it gives the desk back its saved YouTube and Facebook connections.
        </p>
      ) : null}
      <div className="grid gap-4 sm:grid-cols-2">
        <section className="space-y-3 rounded-3xl border border-line bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold">YouTube</h2>
            <Badge tone={youtube.connected ? "good" : "bad"}>{youtube.label}</Badge>
          </div>
          <p className="text-sm leading-6 text-muted">{youtube.detail}</p>
          {!setup.googleReady ? (
            <p className="text-sm text-bad">GOOGLE_OAUTH_CLIENT_ID and GOOGLE_OAUTH_CLIENT_SECRET are not set on Render.</p>
          ) : setup.youtubeChannelId ? (
            <a href={`/api/youtube/oauth/start?channelId=${encodeURIComponent(setup.youtubeChannelId)}`} className={youtube.connected ? "inline-flex rounded-full border border-line px-4 py-2 text-sm hover:bg-[#f6f4ef]" : linkClass}>
              {youtube.connected ? "Connect again" : "Connect YouTube"}
            </a>
          ) : (
            <Link href="/channels" className={linkClass}>Open Channels</Link>
          )}
        </section>

        <section className="space-y-3 rounded-3xl border border-line bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold">Facebook</h2>
            <Badge tone={facebook.connected ? "good" : "bad"}>{facebook.label}</Badge>
          </div>
          <p className="text-sm leading-6 text-muted">{facebook.detail}</p>
          {setup.facebookMissing.length ? (
            <p className="text-sm text-bad">{setup.facebookMissing.join(" and ")} {setup.facebookMissing.length > 1 ? "are" : "is"} not set on Render yet.</p>
          ) : facebook.connected ? (
            <FacebookControls pages={setup.facebookPages} pageId={setup.facebookPageId} />
          ) : (
            <a href="/api/facebook/oauth/start" className={linkClass}>Connect Facebook</a>
          )}
        </section>
      </div>

      <section className="space-y-4 rounded-3xl border border-line bg-white p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold">Dunya Ki Sair (second channel)</h2>
          <Badge tone={why.ready ? "good" : why.connected ? "warn" : "bad"}>{why.label}</Badge>
        </div>
        <p className="text-sm leading-6 text-muted">{why.detail}</p>
        <dl className="grid gap-2 text-sm sm:grid-cols-2">
          <div>
            <dt className="text-muted">YouTube channel id on Render ({WHY_ENV.youtube})</dt>
            <dd className="font-mono">{why.expected || "not set yet"}</dd>
          </div>
          <div>
            <dt className="text-muted">Connected channel</dt>
            <dd className="font-mono">{why.actual || "none"}</dd>
          </div>
          <div>
            <dt className="text-muted">Facebook Page id on Render ({WHY_ENV.facebook})</dt>
            <dd className="font-mono">{why.facebookPageId || "not set yet"}</dd>
          </div>
          <div>
            <dt className="text-muted">Facebook Page</dt>
            <dd>{whyPage ? `${whyPage.pageName} (shared)` : why.facebookPageId ? "Not shared yet: click Connect again on Facebook above and tick the Dunya Ki Sair Page too." : "Set the Page id first."}</dd>
            {!whyPage && sharedPages.length ? (
              <dd className="mt-1 text-xs text-muted">Facebook shared: {sharedPages.map((page) => `${page.name} (${page.id})`).join(", ")}</dd>
            ) : null}
          </div>
        </dl>
        {!setup.googleReady ? (
          <p className="text-sm text-bad">GOOGLE_OAUTH_CLIENT_ID and GOOGLE_OAUTH_CLIENT_SECRET are not set on Render.</p>
        ) : (
          <a href="/api/why/connect" className={why.connected ? "inline-flex rounded-full border border-line px-4 py-2 text-sm hover:bg-[#f6f4ef]" : linkClass}>
            {why.connected ? "Connect Dunya Ki Sair again" : "Connect Dunya Ki Sair YouTube"}
          </a>
        )}
        <p className="text-xs leading-5 text-muted">
          Google asks which account and channel to use: pick Dunya Ki Sair. The desk checks the id and forgets any other channel at once, so Faisal &amp; Bunny videos never go to Dunya Ki Sair, and Dunya Ki Sair videos never go to Faisal &amp; Bunny. Each finished video uploads by itself after the quality check (switch off &quot;Publish by itself&quot; on the Studio page to approve each one).
        </p>
      </section>

      <section className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-line bg-white p-4 text-sm">
        <div>
          <p className="font-medium">Uploads</p>
          <p className="text-muted">
            {setup.uploadsArmed
              ? "Uploads are switched on. Every video that passes the check goes up by itself. This stays on, even after Render restarts (the laptop keeps a copy)."
              : "Uploads are locked. Type ARM UPLOADS here once; it stays on for every future video."}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge tone={setup.uploadsArmed ? "good" : "warn"}>{setup.uploadsArmed ? "On" : "Locked"}</Badge>
        </div>
        <div className="w-full">
          <ArmForm armed={setup.uploadsArmed} />
        </div>
      </section>

      <section className="flex items-start justify-between gap-3 rounded-2xl border border-line bg-white p-4 text-sm">
        <div>
          <p className="font-medium">Laptop worker</p>
          <p className="text-muted">The laptop makes the voice and animation, keeps a backup of both connections, then uploads the video.</p>
          {worker.label !== "Running" ? (
            <p className="mt-2 text-muted">
              On the Windows laptop, open this site and click{" "}
              <a className="font-medium text-foreground underline" href="/api/worker/installer">
                Download installer {INSTALLER_VERSION}
              </a>
              . Open the downloaded Install-Shorts-Desk-{INSTALLER_VERSION}.cmd file once. If Windows asks, choose Keep, then More info and Run anyway. Paste WORKER_TOKEN from Render only into that window.
            </p>
          ) : null}
        </div>
        <Badge tone={worker.label === "Running" ? "good" : worker.label === "Offline" ? "bad" : "warn"}>{worker.label}</Badge>
      </section>

      {!facebook.connected ? (
        <details className="rounded-2xl border border-line bg-white px-4 py-3 text-sm" open={setup.facebookMissing.length > 0}>
          <summary className="cursor-pointer font-medium">Facebook setup, one time</summary>
          <ol className="mt-3 list-decimal space-y-2 pl-5 leading-6 text-muted">
            <li>Open developers.facebook.com, log in with the Facebook account that runs the Page, and choose My Apps, then Create App.</li>
            <li>Pick the use case &quot;Manage everything on your Page&quot; (or type Other, then Business). Name it &quot;Faisal and Bunny Uploader&quot;.</li>
            <li>In the app, open Facebook Login settings and add this Valid OAuth Redirect URI: <code className="break-all text-foreground">https://shorts-desk-k1s9.onrender.com{FACEBOOK_CALLBACK_PATH}</code></li>
            <li>Open App settings, then Basic. Copy the App ID and the App Secret.</li>
            <li>On Render, open the shorts-desk service, then Environment. Add META_APP_ID and META_APP_SECRET, then Save. Render restarts by itself.</li>
            <li>Come back here and click Connect Facebook. Facebook shows its own screen. Tick the Faisal &amp; Bunny Page and allow every permission.</li>
          </ol>
          <p className="mt-3 text-xs text-muted">The app can stay in Development mode, because you are its admin and the admin of the Page. Never paste your Facebook password anywhere on this desk.</p>
        </details>
      ) : null}

      <p className="text-xs leading-5 text-muted">Every YouTube upload is marked &quot;Made for kids&quot; and &quot;Altered or synthetic content: Yes&quot;.</p>
    </div>
  );
}
