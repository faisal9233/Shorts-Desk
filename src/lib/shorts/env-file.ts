import { readFileSync, writeFileSync } from "fs";

export function parseEnv(text: string) {
  const values: Record<string, string> = {};
  for (const raw of text.split(/\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    const body = line.startsWith("export ") ? line.slice("export ".length).trim() : line;
    const eq = body.indexOf("=");
    if (eq <= 0) continue;
    const key = body.slice(0, eq).trim();
    if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(key)) continue;
    values[key] = unquoteEnv(body.slice(eq + 1).trim());
  }
  return values;
}

export function normalizeWorkerToken(value: string, options: { allowAssignment?: boolean } = {}) {
  let token = stripInvisible(value).replace(/\r/g, "").trim();
  token = stripOnePair(token);
  if (options.allowAssignment && /^WORKER_TOKEN=/i.test(token)) token = stripOnePair(token.slice("WORKER_TOKEN=".length));
  return token.trim();
}

export function replaceEnvValue(text: string, key: string, value: string) {
  const values = parseEnv(text);
  values[key] = value;
  return serializeEnv(values, text);
}

export function serializeEnv(values: Record<string, string>, template: string) {
  const seen = new Set<string>();
  const lines = template.split(/\n/).map((raw) => {
    const trimmed = raw.trim();
    if (!trimmed || trimmed.startsWith("#") || !trimmed.includes("=")) return raw.replace(/\r$/, "");
    const body = trimmed.startsWith("export ") ? trimmed.slice("export ".length) : trimmed;
    const key = body.slice(0, body.indexOf("=")).trim();
    if (!Object.prototype.hasOwnProperty.call(values, key)) return raw.replace(/\r$/, "");
    seen.add(key);
    return `${key}=${quoteEnv(values[key] ?? "")}`;
  });
  for (const [key, value] of Object.entries(values)) {
    if (seen.has(key)) continue;
    lines.push(`${key}=${quoteEnv(value)}`);
  }
  return `${lines.join("\n").replace(/\n+$/, "")}\n`;
}

export function loadEnvFile(path = ".env") {
  let text = "";
  try {
    text = readFileSync(path, "utf8");
  } catch {
    return;
  }
  const values = parseEnv(text);
  for (const [key, value] of Object.entries(values)) {
    if (process.env[key] === undefined) process.env[key] = value;
  }
}

export function writeEnvFile(path: string, text: string) {
  writeFileSync(path, text, { encoding: "utf8", mode: 0o600 });
}

function quoteEnv(value: string) {
  if (/[\s#"'\\]/.test(value)) return `"${value.replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
  return value;
}

function unquoteEnv(value: string) {
  if (value.length >= 2 && value.startsWith('"') && value.endsWith('"')) {
    return value.slice(1, -1).replace(/\\(["\\])/g, "$1").replace(/\r$/, "");
  }
  if (value.length >= 2 && value.startsWith("'") && value.endsWith("'")) return value.slice(1, -1).replace(/\r$/, "");
  return value.replace(/\r$/, "");
}

function stripOnePair(value: string) {
  const token = value.trim();
  if (token.length >= 2 && ((token.startsWith('"') && token.endsWith('"')) || (token.startsWith("'") && token.endsWith("'")))) {
    return token.slice(1, -1).trim();
  }
  return token;
}

function stripInvisible(value: string) {
  return value.replace(/[\u200B-\u200D\uFEFF]/g, "");
}
