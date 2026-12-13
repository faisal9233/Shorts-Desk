import { mkdirSync } from "fs";
import { basename, dirname, join } from "path";
import { DatabaseSync } from "node:sqlite";

/** The studio keeps its own database. It never opens the Shorts database or an environment file. */
export function studioDbPath(root = process.cwd()) {
  const file = process.env.SHORTS_STUDIO_DB || join(root, "data", "kids-studio.sqlite");
  const name = basename(file).toLowerCase();
  if (name.startsWith("shorts.sqlite") || name === ".env" || name.startsWith(".env.")) {
    throw new Error("The studio will not open the Shorts database or the environment file.");
  }
  return file;
}

const SCHEMA = `
CREATE TABLE IF NOT EXISTS runs (
  id TEXT PRIMARY KEY,
  day_key TEXT NOT NULL UNIQUE,
  topic_no INTEGER NOT NULL,
  status TEXT NOT NULL,
  started_at TEXT NOT NULL,
  finished_at TEXT,
  output_json TEXT NOT NULL DEFAULT '{}',
  report TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS steps (
  run_id TEXT NOT NULL,
  agent TEXT NOT NULL,
  status TEXT NOT NULL,
  message TEXT NOT NULL DEFAULT '',
  started_at TEXT,
  finished_at TEXT,
  PRIMARY KEY (run_id, agent)
);
CREATE TABLE IF NOT EXISTS topic_progress (
  topic_no INTEGER PRIMARY KEY,
  status TEXT NOT NULL,
  run_id TEXT,
  completed_at TEXT,
  youtube_url TEXT,
  facebook_url TEXT
);
CREATE TABLE IF NOT EXISTS issues (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  area TEXT NOT NULL,
  agent TEXT,
  title TEXT NOT NULL,
  detail TEXT NOT NULL,
  run_id TEXT,
  created_at TEXT NOT NULL,
  resolved_at TEXT
);
CREATE TABLE IF NOT EXISTS social (
  platform TEXT PRIMARY KEY,
  status TEXT NOT NULL,
  detail TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
`;

export function openStudioDb(file = studioDbPath()) {
  mkdirSync(dirname(file), { recursive: true });
  const db = new DatabaseSync(file);
  db.exec("PRAGMA journal_mode = WAL;");
  db.exec(SCHEMA);
  return db;
}

export type StudioDb = ReturnType<typeof openStudioDb>;
