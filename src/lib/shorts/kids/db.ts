import { mkdirSync } from "fs";
import { basename, dirname } from "path";
import { DatabaseSync } from "node:sqlite";
import { isProtectedDatabase } from "./contract";

export function assertKidsPath(file: string) {
  const name = basename(file).toLowerCase();
  if (isProtectedDatabase(name) || name.includes("shorts.sqlite") || name === ".env" || name.startsWith(".env.")) {
    throw new Error("The kids desk will not open the Shorts database or the environment file.");
  }
}

export function openKidsDb(file: string) {
  assertKidsPath(file);
  mkdirSync(dirname(file), { recursive: true });
  const db = new DatabaseSync(file);
  db.exec(`
    CREATE TABLE IF NOT EXISTS episodes (
      id TEXT PRIMARY KEY,
      day_key TEXT NOT NULL UNIQUE,
      stage TEXT NOT NULL,
      title TEXT NOT NULL,
      status TEXT NOT NULL,
      upload INTEGER NOT NULL,
      payload_json TEXT NOT NULL,
      created_at TEXT NOT NULL
    )
  `);
  return db;
}
