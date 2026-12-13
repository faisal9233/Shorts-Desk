import { mkdirSync, readFileSync, renameSync, writeFileSync } from "fs";
import { join } from "path";

/**
 * The upload lock (ARM UPLOADS / LOCK UPLOADS) lives in the desk's settings, which Render's free disk forgets on a restart.
 * The laptop keeps a copy, so the owner's choice comes back by itself. The newer choice always wins.
 */
export type ArmState = { armed: boolean; at: string };
export const ARMED_AT_SETTING = "upload_armed_at";

type SettingsStore = { setting(key: string): string | null | undefined; setSetting(key: string, value: string): void };

export function parseArm(value: unknown): ArmState | null {
  if (!value || typeof value !== "object") return null;
  const { armed, at } = value as { armed?: unknown; at?: unknown };
  if (typeof armed !== "boolean" || typeof at !== "string" || Number.isNaN(Date.parse(at))) return null;
  return { armed, at: new Date(at).toISOString() };
}

export function deskArm(store: SettingsStore): ArmState | null {
  const at = store.setting(ARMED_AT_SETTING);
  if (!at) return null;
  return { armed: store.setting("upload_armed") === "true", at };
}

export function setArm(store: SettingsStore, armed: boolean, now = new Date()) {
  store.setSetting("upload_armed", armed ? "true" : "false");
  store.setSetting(ARMED_AT_SETTING, now.toISOString());
}

/** Takes the laptop's copy when the desk has none (it restarted) or an older one. */
export function restoreArm(store: SettingsStore, fromLaptop: unknown) {
  const backup = parseArm(fromLaptop);
  if (!backup) return false;
  const current = deskArm(store);
  if (current && current.at >= backup.at) return false;
  store.setSetting("upload_armed", backup.armed ? "true" : "false");
  store.setSetting(ARMED_AT_SETTING, backup.at);
  return true;
}

export function armBackupPath(root: string) {
  return join(root, "data", "upload-lock-backup.json");
}

export function readArmBackup(root: string) {
  try {
    return parseArm(JSON.parse(readFileSync(armBackupPath(root), "utf8")));
  } catch {
    return null;
  }
}

export function writeArmBackup(root: string, saved: ArmState | null, fromDesk: unknown) {
  const incoming = parseArm(fromDesk);
  if (!incoming || (saved && saved.at >= incoming.at)) return saved;
  try {
    mkdirSync(join(root, "data"), { recursive: true });
    const file = armBackupPath(root);
    writeFileSync(`${file}.tmp`, JSON.stringify(incoming));
    renameSync(`${file}.tmp`, file);
  } catch {
    return saved;
  }
  return incoming;
}
