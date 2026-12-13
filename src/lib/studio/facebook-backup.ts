import { mkdirSync, readFileSync, renameSync, writeFileSync } from "fs";
import { join } from "path";
import { parseFacebookRecord, type FacebookRecord } from "./facebook";

/** The laptop's copy of the Facebook connection. The token inside stays encrypted with the desk's TOKEN_SECRET. */
export function facebookBackupPath(root: string) {
  return join(root, "data", "facebook-backup.json");
}

export function readFacebookBackup(root: string): FacebookRecord | null {
  try {
    return parseFacebookRecord(readFileSync(facebookBackupPath(root), "utf8"));
  } catch {
    return null;
  }
}

/** Keeps the newer of the saved copy and the desk's copy. Returns the record that was kept. */
export function writeFacebookBackup(root: string, saved: FacebookRecord | null, fromDesk: unknown) {
  const incoming = parseFacebookRecord(fromDesk);
  if (!incoming || (saved && saved.updatedAt >= incoming.updatedAt)) return saved;
  try {
    mkdirSync(join(root, "data"), { recursive: true });
    const file = facebookBackupPath(root);
    writeFileSync(`${file}.tmp`, JSON.stringify(incoming), { mode: 0o600 });
    renameSync(`${file}.tmp`, file);
  } catch {
    return saved;
  }
  return incoming;
}
