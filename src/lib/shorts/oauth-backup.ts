import { mkdirSync, readFileSync, renameSync, writeFileSync } from "fs";
import { join } from "path";
export type OauthMirror = {
  deskChannelId: string;
  youtubeChannelId: string | null;
  payload: string;
  expiry: string | null;
  scope: string;
  updatedAt: string;
  dailyTarget?: number;
  deskChannelName?: string;
};

export function oauthBackupPath(root: string) {
  return join(root, "data", "oauth-backup.json");
}

export function parseOauthBackup(value: unknown): OauthMirror[] {
  if (!Array.isArray(value)) return [];
  const items: OauthMirror[] = [];
  for (const entry of value) {
    if (!entry || typeof entry !== "object") continue;
    const row = entry as Record<string, unknown>;
    const deskChannelId = typeof row.deskChannelId === "string" ? row.deskChannelId.slice(0, 80) : "";
    const payload = typeof row.payload === "string" ? row.payload : "";
    const scope = typeof row.scope === "string" ? row.scope.slice(0, 500) : "";
    const updatedAt = typeof row.updatedAt === "string" ? row.updatedAt.slice(0, 40) : "";
    const youtubeChannelId = typeof row.youtubeChannelId === "string" && row.youtubeChannelId ? row.youtubeChannelId.slice(0, 80) : null;
    const expiry = typeof row.expiry === "string" && row.expiry ? row.expiry.slice(0, 40) : null;
    const dailyTarget = typeof row.dailyTarget === "number" && Number.isInteger(row.dailyTarget) && row.dailyTarget >= 1 ? row.dailyTarget : undefined;
    const deskChannelName = typeof row.deskChannelName === "string" && row.deskChannelName ? row.deskChannelName.slice(0, 80) : undefined;
    if (deskChannelId.length < 8 || payload.length < 16 || payload.length > 8000 || updatedAt.length < 10) continue;
    items.push({ deskChannelId, youtubeChannelId, payload, expiry, scope, updatedAt, dailyTarget, ...(deskChannelName ? { deskChannelName } : {}) });
    if (items.length === 5) break;
  }
  return items;
}

export function readOauthBackup(root: string) {
  try {
    return parseOauthBackup(JSON.parse(readFileSync(oauthBackupPath(root), "utf8")));
  } catch {
    return [];
  }
}

export function writeOauthBackup(root: string, items: OauthMirror[]) {
  const file = oauthBackupPath(root);
  mkdirSync(join(root, "data"), { recursive: true });
  const temporary = `${file}.tmp`;
  writeFileSync(temporary, JSON.stringify(items), { mode: 0o600 });
  renameSync(temporary, file);
}

export function mergeOauthBackup(local: OauthMirror[], remote: OauthMirror[]) {
  const byKey = new Map<string, OauthMirror>();
  for (const item of [...local, ...remote]) {
    const key = item.youtubeChannelId || item.deskChannelId;
    const previous = byKey.get(key);
    if (!previous || item.updatedAt >= previous.updatedAt) byKey.set(key, item);
  }
  return [...byKey.values()];
}
