import { mkdirSync } from "fs";
import { dirname } from "path";
import { DatabaseSync } from "node:sqlite";
import { randomUUID } from "crypto";
import { generationCommitments, planActivation, planChannel, readDailyTarget, slotsUsed } from "./channels";
import type { OauthMirror } from "./oauth-backup";
import { decryptSecret, encryptSecret } from "./crypto";
import type {
  AgentName,
  AgentTask,
  Angle,
  Channel,
  QualityReport,
  QueueItem,
  Scene,
  TopicBrief,
  TopicJob,
  VideoRecord,
  VideoStatus,
} from "./types";
import { assertTransition } from "./transitions";
import { startOfSgtDay } from "./time";

const SCHEMA = `
CREATE TABLE IF NOT EXISTS channels (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  youtube_channel_id TEXT,
  niche TEXT NOT NULL,
  connection_status TEXT NOT NULL,
  daily_target INTEGER NOT NULL,
  activation TEXT NOT NULL,
  agent_status TEXT NOT NULL,
  subscriber_count INTEGER,
  total_views INTEGER,
  views_source TEXT NOT NULL,
  revenue_micros INTEGER,
  revenue_source TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS videos (
  id TEXT PRIMARY KEY,
  channel_id TEXT NOT NULL,
  title TEXT NOT NULL,
  topic TEXT NOT NULL,
  angle TEXT NOT NULL,
  status TEXT NOT NULL,
  script TEXT NOT NULL,
  description TEXT NOT NULL,
  tags_json TEXT NOT NULL,
  brief_json TEXT,
  scenes_json TEXT NOT NULL,
  content_identity TEXT NOT NULL,
  quality_json TEXT,
  error TEXT,
  file_path TEXT,
  thumbnail_path TEXT,
  captions_path TEXT,
  youtube_video_id TEXT,
  youtube_url TEXT,
  duration_sec REAL,
  width INTEGER,
  height INTEGER,
  disclosure TEXT NOT NULL,
  created_at TEXT NOT NULL,
  uploaded_at TEXT
);
CREATE TABLE IF NOT EXISTS agent_tasks (
  id TEXT PRIMARY KEY,
  agent TEXT NOT NULL,
  task TEXT NOT NULL,
  channel_id TEXT,
  video_id TEXT,
  started_at TEXT NOT NULL,
  completed_at TEXT,
  tools_json TEXT NOT NULL,
  success INTEGER NOT NULL,
  error TEXT,
  next_action TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS publish_queue (
  id TEXT PRIMARY KEY,
  video_id TEXT NOT NULL,
  state TEXT NOT NULL,
  reason TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS topic_queue (
  id TEXT PRIMARY KEY,
  channel_id TEXT NOT NULL,
  topic TEXT NOT NULL,
  source_notes TEXT NOT NULL,
  angle TEXT,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS oauth_tokens (
  channel_id TEXT PRIMARY KEY,
  payload TEXT NOT NULL,
  expiry TEXT,
  scope TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS oauth_states (
  state TEXT PRIMARY KEY,
  channel_id TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS quota_days (
  day TEXT PRIMARY KEY,
  units_used INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
`;

export class ShortsStore {
  constructor(
    private readonly db: DatabaseSync,
    private readonly tokenSecret: string,
  ) {}

  static open(path: string, tokenSecret: string) {
    mkdirSync(dirname(path), { recursive: true });
    const db = new DatabaseSync(path);
    db.exec("PRAGMA journal_mode = WAL; PRAGMA busy_timeout = 5000;");
    db.exec(SCHEMA);
    try {
      db.exec("ALTER TABLE topic_queue ADD COLUMN claimed_at TEXT");
    } catch {
      // The column already exists on databases created after the worker queue.
    }
    try {
      db.exec("ALTER TABLE topic_queue ADD COLUMN result_video_id TEXT");
    } catch {
      // The column already exists on databases created after job results were linked.
    }
    try {
      db.exec("ALTER TABLE topic_queue ADD COLUMN batch_id TEXT");
    } catch {
      // The column already exists on databases created after daily runs.
    }
    db.exec(`CREATE TABLE IF NOT EXISTS oauth_mirror (
      id INTEGER PRIMARY KEY CHECK (id = 1),
      payload TEXT NOT NULL,
      updated_at TEXT NOT NULL
    );`);
    db.exec(`CREATE TABLE IF NOT EXISTS daily_batches (
      id TEXT PRIMARY KEY,
      channel_id TEXT NOT NULL,
      day_key TEXT NOT NULL,
      created_at TEXT NOT NULL,
      UNIQUE(channel_id, day_key)
    );`);
    const store = new ShortsStore(db, tokenSecret);
    store.ensureSettings();
    return store;
  }

  close() {
    this.db.close();
  }

  private ensureSettings() {
    const defaults: Record<string, string> = {
      expansion_unlocked: "false",
      upload_armed: "false",
      max_channels: "10",
    };
    for (const [key, value] of Object.entries(defaults)) {
      this.db.prepare("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO NOTHING").run(key, value);
    }
  }

  setting(key: string) {
    return this.db.prepare("SELECT value FROM settings WHERE key = ?").get(key)?.value as string | undefined;
  }

  setSetting(key: string, value: string) {
    this.db.prepare("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value").run(key, value);
  }

  /** Encrypts a value with the desk's token secret. Used for tokens that are not YouTube channel tokens. */
  sealSecret(plain: string) {
    return encryptSecret(plain, this.tokenSecret);
  }

  openSecret(payload: string) {
    try {
      return decryptSecret(payload, this.tokenSecret);
    } catch {
      return null;
    }
  }

  uploadArmed() {
    return this.setting("upload_armed") === "true";
  }

  listChannels() {
    return this.db.prepare("SELECT * FROM channels ORDER BY created_at ASC").all().map(mapChannel);
  }

  getChannel(id: string) {
    const row = this.db.prepare("SELECT * FROM channels WHERE id = ?").get(id);
    return row ? mapChannel(row) : null;
  }

  createChannel(input: { name: string; niche: string; dailyTarget?: number }, now = new Date()) {
    const planned = planChannel(this.listChannels(), input, now.toISOString(), randomUUID());
    if (!planned.ok) return planned;
    const channel = planned.channel;
    this.db
      .prepare(
        `INSERT INTO channels (
          id, name, youtube_channel_id, niche, connection_status, daily_target, activation, agent_status,
          subscriber_count, total_views, views_source, revenue_micros, revenue_source, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      )
      .run(
        channel.id,
        channel.name,
        channel.youtubeChannelId,
        channel.niche,
        channel.connectionStatus,
        channel.dailyTarget,
        channel.activation,
        channel.agentStatus,
        channel.subscriberCount,
        channel.totalViews,
        channel.viewsSource,
        channel.revenueMicros,
        channel.revenueSource,
        channel.createdAt,
      );
    return { ok: true as const, channel };
  }

  activateChannel(channelId: string, replacePilot: boolean) {
    const planned = planActivation(this.listChannels(), channelId, replacePilot);
    if (!planned.ok) return planned;
    for (const id of planned.demoteIds) {
      this.db.prepare("UPDATE channels SET activation = 'standby' WHERE id = ?").run(id);
    }
    this.db.prepare("UPDATE channels SET activation = 'pilot' WHERE id = ?").run(channelId);
    return { ok: true as const, channel: this.getChannel(channelId) };
  }

  setAgentStatus(channelId: string, status: Channel["agentStatus"]) {
    this.db.prepare("UPDATE channels SET agent_status = ? WHERE id = ?").run(status, channelId);
  }

  setConnection(channelId: string, status: Channel["connectionStatus"], youtubeChannelId?: string | null) {
    this.db
      .prepare("UPDATE channels SET connection_status = ?, youtube_channel_id = COALESCE(?, youtube_channel_id) WHERE id = ?")
      .run(status, youtubeChannelId ?? null, channelId);
  }

  setDailyTarget(channelId: string, value: number) {
    const channel = this.getChannel(channelId);
    if (!channel) return { ok: false as const, reason: "Channel not found." };
    const parsed = readDailyTarget(value);
    if (!parsed.ok) return { ok: false as const, reason: parsed.message, dailyTarget: channel.dailyTarget };
    this.db.prepare("UPDATE channels SET daily_target = ? WHERE id = ?").run(parsed.value, channelId);
    const next = this.getChannel(channelId);
    return { ok: true as const, channel: next!, dailyTarget: parsed.value };
  }

  generationUsed(channelId: string, now = new Date()) {
    return generationCommitments(
      this.listVideos().map((video) => ({ channelId: video.channelId, status: video.status, createdAt: video.createdAt })),
      this.listTopics().map((job) => ({
        channelId: job.channelId,
        status: job.status,
        createdAt: job.createdAt,
        resultVideoId: job.resultVideoId,
      })),
      channelId,
      startOfSgtDay(now).getTime(),
    );
  }

  slotsUsed(channelId: string, now = new Date()) {
    const videos = this.listVideos().map((video) => ({
      channelId: video.channelId,
      status: video.status,
      createdAt: video.createdAt,
    }));
    return slotsUsed(videos, channelId, startOfSgtDay(now).getTime());
  }

  publishedToday(channelId: string, now = new Date()) {
    const start = startOfSgtDay(now).getTime();
    return this.listVideos().filter((video) => {
      if (video.channelId !== channelId || video.status !== "published" || !video.uploadedAt) return false;
      return new Date(video.uploadedAt).getTime() >= start;
    }).length;
  }

  listVideos() {
    return this.db.prepare("SELECT * FROM videos ORDER BY created_at DESC").all().map(mapVideo);
  }

  getVideo(id: string) {
    const row = this.db.prepare("SELECT * FROM videos WHERE id = ?").get(id);
    return row ? mapVideo(row) : null;
  }

  identities() {
    return this.db.prepare("SELECT content_identity FROM videos").all().map((row) => String(row.content_identity));
  }

  scripts() {
    return this.db.prepare("SELECT script FROM videos WHERE status != 'failed'").all().map((row) => String(row.script));
  }

  insertVideo(video: VideoRecord) {
    this.db
      .prepare(
        `INSERT INTO videos (
          id, channel_id, title, topic, angle, status, script, description, tags_json, brief_json, scenes_json,
          content_identity, quality_json, error, file_path, thumbnail_path, captions_path, youtube_video_id,
          youtube_url, duration_sec, width, height, disclosure, created_at, uploaded_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      )
      .run(
        video.id,
        video.channelId,
        video.title,
        video.topic,
        video.angle,
        video.status,
        video.script,
        video.description,
        JSON.stringify(video.tags),
        video.brief ? JSON.stringify(video.brief) : null,
        JSON.stringify(video.scenes),
        video.contentIdentity,
        video.quality ? JSON.stringify(video.quality) : null,
        video.error,
        video.filePath,
        video.thumbnailPath,
        video.captionsPath,
        video.youtubeVideoId,
        video.youtubeUrl,
        video.durationSec,
        video.width,
        video.height,
        video.disclosure,
        video.createdAt,
        video.uploadedAt,
      );
  }

  saveFields(videoId: string, patch: Partial<VideoRecord>) {
    const current = this.getVideo(videoId);
    if (!current) throw new Error("Video not found.");
    const next = { ...current, ...patch, status: current.status };
    this.writeVideo(next);
    return next;
  }

  transition(videoId: string, to: VideoStatus, patch: Partial<VideoRecord> = {}) {
    const current = this.getVideo(videoId);
    if (!current) throw new Error("Video not found.");
    assertTransition(current.status, to);
    const next = { ...current, ...patch, status: to };
    this.writeVideo(next);
    return next;
  }

  private writeVideo(next: VideoRecord) {
    this.db
      .prepare(
        `UPDATE videos SET status = ?, title = ?, script = ?, description = ?, tags_json = ?, quality_json = ?, error = ?,
         file_path = ?, thumbnail_path = ?, captions_path = ?, youtube_video_id = ?, youtube_url = ?, duration_sec = ?,
         width = ?, height = ?, uploaded_at = ? WHERE id = ?`,
      )
      .run(
        next.status,
        next.title,
        next.script,
        next.description,
        JSON.stringify(next.tags),
        next.quality ? JSON.stringify(next.quality) : null,
        next.error,
        next.filePath,
        next.thumbnailPath,
        next.captionsPath,
        next.youtubeVideoId,
        next.youtubeUrl,
        next.durationSec,
        next.width,
        next.height,
        next.uploadedAt,
        next.id,
      );
  }

  addTask(task: Omit<AgentTask, "id">) {
    const id = randomUUID();
    this.db
      .prepare(
        `INSERT INTO agent_tasks (
          id, agent, task, channel_id, video_id, started_at, completed_at, tools_json, success, error, next_action
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      )
      .run(
        id,
        task.agent,
        task.task,
        task.channelId,
        task.videoId,
        task.startedAt,
        task.completedAt,
        JSON.stringify(task.tools),
        task.success ? 1 : 0,
        task.error,
        task.nextAction,
      );
    return id;
  }

  listTasks() {
    return this.db.prepare("SELECT * FROM agent_tasks ORDER BY started_at DESC").all().map(mapTask);
  }

  enqueue(videoId: string, state: QueueItem["state"], reason: string, now = new Date()) {
    const existing = this.db.prepare("SELECT id FROM publish_queue WHERE video_id = ?").get(videoId);
    const stamp = now.toISOString();
    if (existing) {
      this.db.prepare("UPDATE publish_queue SET state = ?, reason = ?, updated_at = ? WHERE video_id = ?").run(state, reason, stamp, videoId);
      return String(existing.id);
    }
    const id = randomUUID();
    this.db
      .prepare("INSERT INTO publish_queue (id, video_id, state, reason, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)")
      .run(id, videoId, state, reason, stamp, stamp);
    return id;
  }

  listQueue() {
    return this.db.prepare("SELECT * FROM publish_queue ORDER BY updated_at DESC").all().map(mapQueue);
  }

  queueFor(videoId: string) {
    const row = this.db.prepare("SELECT * FROM publish_queue WHERE video_id = ?").get(videoId);
    return row ? mapQueue(row) : null;
  }

  addTopic(input: { channelId: string; topic: string; sourceNotes: string; angle?: Angle | null; batchId?: string | null }, now = new Date()) {
    const id = randomUUID();
    this.db
      .prepare("INSERT INTO topic_queue (id, channel_id, topic, source_notes, angle, status, created_at, batch_id) VALUES (?, ?, ?, ?, ?, 'pending', ?, ?)")
      .run(id, input.channelId, input.topic, input.sourceNotes, input.angle ?? null, now.toISOString(), input.batchId ?? null);
    return id;
  }

  insertDailyBatch(input: { channelId: string; dayKey: string }, now = new Date()) {
    const id = randomUUID();
    this.db
      .prepare("INSERT INTO daily_batches (id, channel_id, day_key, created_at) VALUES (?, ?, ?, ?)")
      .run(id, input.channelId, input.dayKey, now.toISOString());
    return id;
  }

  dailyBatch(channelId: string, dayKey: string) {
    const row = this.db.prepare("SELECT * FROM daily_batches WHERE channel_id = ? AND day_key = ?").get(channelId, dayKey) as
      | { id: string; channel_id: string; day_key: string; created_at: string }
      | undefined;
    if (!row) return null;
    return { id: String(row.id), channelId: String(row.channel_id), dayKey: String(row.day_key), createdAt: String(row.created_at) };
  }

  topicsInBatch(batchId: string) {
    return this.db.prepare("SELECT * FROM topic_queue WHERE batch_id = ? ORDER BY created_at ASC").all(batchId).map(mapTopic);
  }

  claimNextTopic(now = new Date(), maxAgeMs = 20 * 60 * 1000) {
    const cutoff = new Date(now.getTime() - maxAgeMs).toISOString();
    this.db
      .prepare("UPDATE topic_queue SET status = 'pending', claimed_at = NULL WHERE status = 'claimed' AND claimed_at IS NOT NULL AND claimed_at < ?")
      .run(cutoff);
    const row = this.db.prepare("SELECT id FROM topic_queue WHERE status = 'pending' ORDER BY created_at ASC LIMIT 1").get();
    if (!row) return null;
    const id = String(row.id);
    this.db.prepare("UPDATE topic_queue SET status = 'claimed', claimed_at = ? WHERE id = ? AND status = 'pending'").run(now.toISOString(), id);
    return this.topic(id);
  }

  topic(id: string) {
    const row = this.db.prepare("SELECT * FROM topic_queue WHERE id = ?").get(id);
    return row ? mapTopic(row) : null;
  }

  nextTopic(channelId: string) {
    const row = this.db
      .prepare("SELECT * FROM topic_queue WHERE channel_id = ? AND status = 'pending' ORDER BY created_at ASC LIMIT 1")
      .get(channelId);
    return row ? mapTopic(row) : null;
  }

  finishTopic(id: string, status: "done" | "failed") {
    this.db.prepare("UPDATE topic_queue SET status = ? WHERE id = ?").run(status, id);
  }

  releaseTopic(id: string) {
    this.db
      .prepare("UPDATE topic_queue SET status = 'pending', claimed_at = NULL WHERE id = ? AND status IN ('claimed', 'pending')")
      .run(id);
  }

  reopenTopic(id: string) {
    this.db.prepare("UPDATE topic_queue SET status = 'pending', claimed_at = NULL WHERE id = ?").run(id);
  }

  attachTopicResult(id: string, videoId: string) {
    this.db.prepare("UPDATE topic_queue SET result_video_id = ? WHERE id = ?").run(videoId, id);
  }

  listTopics() {
    return this.db.prepare("SELECT * FROM topic_queue ORDER BY created_at DESC").all().map(mapTopic);
  }

  saveOauthState(state: string, channelId: string, now = new Date()) {
    this.db.prepare("INSERT INTO oauth_states (state, channel_id, created_at) VALUES (?, ?, ?)").run(state, channelId, now.toISOString());
  }

  takeOauthState(state: string) {
    const row = this.db.prepare("SELECT channel_id FROM oauth_states WHERE state = ?").get(state);
    if (!row) return null;
    this.db.prepare("DELETE FROM oauth_states WHERE state = ?").run(state);
    return String(row.channel_id);
  }

  saveToken(channelId: string, token: { accessToken: string; refreshToken?: string; expiry?: string; scope: string }, now = new Date()) {
    const existing = this.readToken(channelId);
    const refreshToken = token.refreshToken || existing?.refreshToken || "";
    const payload = encryptSecret(JSON.stringify({ accessToken: token.accessToken, refreshToken }), this.tokenSecret);
    this.db
      .prepare(
        `INSERT INTO oauth_tokens (channel_id, payload, expiry, scope, updated_at) VALUES (?, ?, ?, ?, ?)
         ON CONFLICT(channel_id) DO UPDATE SET payload = excluded.payload, expiry = excluded.expiry, scope = excluded.scope, updated_at = excluded.updated_at`,
      )
      .run(channelId, payload, token.expiry ?? null, token.scope, now.toISOString());
    this.setConnection(channelId, "connected");
  }

  listTokenMirrors(): OauthMirror[] {
    const rows = this.db
      .prepare(
        `SELECT t.channel_id, t.payload, t.expiry, t.scope, t.updated_at, c.youtube_channel_id, c.daily_target, c.name
         FROM oauth_tokens t JOIN channels c ON c.id = t.channel_id`,
      )
      .all() as Array<Record<string, unknown>>;
    return rows.map((row) => ({
      deskChannelId: String(row.channel_id),
      youtubeChannelId: row.youtube_channel_id ? String(row.youtube_channel_id) : null,
      payload: String(row.payload),
      expiry: row.expiry ? String(row.expiry) : null,
      scope: String(row.scope),
      updatedAt: String(row.updated_at),
      dailyTarget: Number(row.daily_target),
      deskChannelName: String(row.name),
    }));
  }

  /** Forgets one channel's YouTube connection (used when the wrong channel was chosen). */
  dropToken(channelId: string) {
    this.db.prepare("DELETE FROM oauth_tokens WHERE channel_id = ?").run(channelId);
    this.db.prepare("UPDATE channels SET connection_status = 'not_connected', youtube_channel_id = NULL WHERE id = ?").run(channelId);
  }

  restoreTokenMirror(item: OauthMirror, now = new Date()) {
    let decoded: { refreshToken?: string };
    try {
      decoded = JSON.parse(decryptSecret(item.payload, this.tokenSecret)) as { refreshToken?: string };
    } catch {
      return { restored: false as const, reason: "The saved YouTube connection could not be read. Nothing was changed." };
    }
    if (!decoded.refreshToken) {
      return { restored: false as const, reason: "The saved YouTube connection has no refresh token. Nothing was changed." };
    }
    const channels = this.listChannels();
    const byDesk = channels.find((channel) => channel.id === item.deskChannelId);
    const byYoutube = item.youtubeChannelId ? channels.find((channel) => channel.youtubeChannelId === item.youtubeChannelId) : undefined;
    if (byDesk && byYoutube && byDesk.id !== byYoutube.id) {
      return { restored: false as const, reason: "The saved YouTube channel does not match this channel. Nothing was changed." };
    }
    const pilot = channels.find((channel) => channel.activation === "pilot");
    const channel = byDesk || byYoutube || (pilot && !pilot.youtubeChannelId ? pilot : undefined);
    if (!channel) {
      return { restored: false as const, reason: "No matching channel was available. Nothing was changed." };
    }
    if (channel.youtubeChannelId && item.youtubeChannelId && channel.youtubeChannelId !== item.youtubeChannelId) {
      return { restored: false as const, reason: "The saved YouTube channel does not match this channel. Nothing was changed." };
    }
    if (this.hasToken(channel.id)) {
      return { restored: false as const, reason: "A YouTube connection is already stored. It was not replaced." };
    }
    if (!channel.youtubeChannelId && item.youtubeChannelId) {
      this.db
        .prepare("UPDATE channels SET youtube_channel_id = ? WHERE id = ? AND youtube_channel_id IS NULL")
        .run(item.youtubeChannelId, channel.id);
    }
    const updatedAt = /^\d{4}-\d{2}-\d{2}T/.test(item.updatedAt) ? item.updatedAt : now.toISOString();
    this.db
      .prepare(
        `INSERT INTO oauth_tokens (channel_id, payload, expiry, scope, updated_at) VALUES (?, ?, ?, ?, ?)
         ON CONFLICT(channel_id) DO NOTHING`,
      )
      .run(channel.id, item.payload, item.expiry, item.scope || "youtube", updatedAt);
    this.setConnection(channel.id, "connected");
    if (item.dailyTarget != null) this.setDailyTarget(channel.id, item.dailyTarget);
    return { restored: true as const, reason: "The saved YouTube connection was restored." };
  }

  rewriteFailedVideo(id: string, video: VideoRecord, status: VideoStatus) {
    const current = this.getVideo(id);
    if (!current || current.status !== "failed" || current.channelId !== video.channelId) return null;
    if (status === "published") return null;
    this.db
      .prepare(
        `UPDATE videos SET title = ?, topic = ?, angle = ?, status = ?, script = ?, description = ?, tags_json = ?, brief_json = ?,
         scenes_json = ?, content_identity = ?, quality_json = ?, error = ?, file_path = ?, thumbnail_path = ?, captions_path = ?,
         youtube_video_id = NULL, youtube_url = NULL, duration_sec = ?, width = ?, height = ?, disclosure = ?, uploaded_at = NULL
         WHERE id = ? AND status = 'failed'`,
      )
      .run(
        video.title,
        video.topic,
        video.angle,
        status,
        video.script,
        video.description,
        JSON.stringify(video.tags),
        video.brief ? JSON.stringify(video.brief) : null,
        JSON.stringify(video.scenes),
        video.contentIdentity,
        video.quality ? JSON.stringify(video.quality) : null,
        video.error,
        video.filePath,
        video.thumbnailPath,
        video.captionsPath,
        video.durationSec,
        video.width,
        video.height,
        video.disclosure,
        id,
      );
    return this.getVideo(id);
  }

  hasToken(channelId: string) {
    return Boolean(this.db.prepare("SELECT channel_id FROM oauth_tokens WHERE channel_id = ?").get(channelId));
  }

  readToken(channelId: string) {
    const row = this.db.prepare("SELECT payload, expiry, scope FROM oauth_tokens WHERE channel_id = ?").get(channelId);
    if (!row) return null;
    const decoded = JSON.parse(decryptSecret(String(row.payload), this.tokenSecret)) as { accessToken: string; refreshToken: string };
    return { ...decoded, expiry: row.expiry ? String(row.expiry) : null, scope: String(row.scope) };
  }

  quotaUsed(day: string) {
    const row = this.db.prepare("SELECT units_used FROM quota_days WHERE day = ?").get(day);
    return row ? Number(row.units_used) : 0;
  }

  readOauthMirror() {
    const row = this.db.prepare("SELECT payload FROM oauth_mirror WHERE id = 1").get() as { payload?: string } | undefined;
    if (!row?.payload) return [];
    try {
      return JSON.parse(row.payload) as unknown;
    } catch {
      return [];
    }
  }

  saveOauthMirror(payload: string, now = new Date()) {
    this.db
      .prepare(
        `INSERT INTO oauth_mirror (id, payload, updated_at) VALUES (1, ?, ?)
         ON CONFLICT(id) DO UPDATE SET payload = excluded.payload, updated_at = excluded.updated_at`,
      )
      .run(payload, now.toISOString());
  }

  clearGeneratedRecords() {
    const videos = this.listVideos().length;
    const jobs = this.listTopics().length;
    this.db.exec("DELETE FROM publish_queue; DELETE FROM topic_queue; DELETE FROM daily_batches; DELETE FROM agent_tasks; DELETE FROM videos;");
    return { videos, jobs };
  }

  addQuota(day: string, units: number) {
    this.db
      .prepare(
        `INSERT INTO quota_days (day, units_used) VALUES (?, ?)
         ON CONFLICT(day) DO UPDATE SET units_used = units_used + excluded.units_used`,
      )
      .run(day, units);
  }
}

function mapChannel(row: Record<string, unknown>): Channel {
  return {
    id: String(row.id),
    name: String(row.name),
    youtubeChannelId: row.youtube_channel_id ? String(row.youtube_channel_id) : null,
    niche: String(row.niche),
    connectionStatus: String(row.connection_status) as Channel["connectionStatus"],
    dailyTarget: Number(row.daily_target),
    activation: String(row.activation) as Channel["activation"],
    agentStatus: String(row.agent_status) as Channel["agentStatus"],
    subscriberCount: row.subscriber_count == null ? null : Number(row.subscriber_count),
    totalViews: row.total_views == null ? null : Number(row.total_views),
    viewsSource: String(row.views_source) as Channel["viewsSource"],
    revenueMicros: row.revenue_micros == null ? null : Number(row.revenue_micros),
    revenueSource: String(row.revenue_source) as Channel["revenueSource"],
    createdAt: String(row.created_at),
  };
}

function mapVideo(row: Record<string, unknown>): VideoRecord {
  return {
    id: String(row.id),
    channelId: String(row.channel_id),
    title: String(row.title),
    topic: String(row.topic),
    angle: String(row.angle) as Angle,
    status: String(row.status) as VideoStatus,
    script: String(row.script),
    description: String(row.description),
    tags: JSON.parse(String(row.tags_json || "[]")) as string[],
    brief: row.brief_json ? (JSON.parse(String(row.brief_json)) as TopicBrief) : null,
    scenes: JSON.parse(String(row.scenes_json || "[]")) as Scene[],
    contentIdentity: String(row.content_identity),
    quality: row.quality_json ? (JSON.parse(String(row.quality_json)) as QualityReport) : null,
    error: row.error ? String(row.error) : null,
    filePath: row.file_path ? String(row.file_path) : null,
    thumbnailPath: row.thumbnail_path ? String(row.thumbnail_path) : null,
    captionsPath: row.captions_path ? String(row.captions_path) : null,
    youtubeVideoId: row.youtube_video_id ? String(row.youtube_video_id) : null,
    youtubeUrl: row.youtube_url ? String(row.youtube_url) : null,
    durationSec: row.duration_sec == null ? null : Number(row.duration_sec),
    width: row.width == null ? null : Number(row.width),
    height: row.height == null ? null : Number(row.height),
    disclosure: String(row.disclosure),
    createdAt: String(row.created_at),
    uploadedAt: row.uploaded_at ? String(row.uploaded_at) : null,
  };
}

function mapTask(row: Record<string, unknown>): AgentTask {
  return {
    id: String(row.id),
    agent: String(row.agent) as AgentName,
    task: String(row.task),
    channelId: row.channel_id ? String(row.channel_id) : null,
    videoId: row.video_id ? String(row.video_id) : null,
    startedAt: String(row.started_at),
    completedAt: row.completed_at ? String(row.completed_at) : null,
    tools: JSON.parse(String(row.tools_json || "[]")) as string[],
    success: Number(row.success) === 1,
    error: row.error ? String(row.error) : null,
    nextAction: String(row.next_action),
  };
}

function mapQueue(row: Record<string, unknown>): QueueItem {
  return {
    id: String(row.id),
    videoId: String(row.video_id),
    state: String(row.state) as QueueItem["state"],
    reason: String(row.reason),
    createdAt: String(row.created_at),
    updatedAt: String(row.updated_at),
  };
}

function mapTopic(row: Record<string, unknown>): TopicJob {
  return {
    id: String(row.id),
    channelId: String(row.channel_id),
    topic: String(row.topic),
    sourceNotes: String(row.source_notes),
    angle: row.angle ? (String(row.angle) as Angle) : null,
    status: String(row.status) as TopicJob["status"],
    createdAt: String(row.created_at),
    claimedAt: row.claimed_at ? String(row.claimed_at) : null,
    resultVideoId: row.result_video_id ? String(row.result_video_id) : null,
    batchId: row.batch_id ? String(row.batch_id) : null,
  };
}
