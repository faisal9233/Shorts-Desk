import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = process.env.SHORTS_DESK_ROOT || join(dirname(fileURLToPath(import.meta.url)), "..");
process.chdir(root);

const required = [
  "src/worker-supervisor.ts",
  "src/worker.ts",
  "src/lib/shorts/worker-supervisor.ts",
  "node_modules/tsx/dist/cli.mjs",
];
for (const relative of required) {
  const path = join(root, relative);
  if (existsSync(path)) continue;
  console.error(`ERR_MODULE_NOT_FOUND ${relative}`);
  console.error(`Missing file: ${path}`);
  process.exit(2);
}

const child = spawn(
  process.execPath,
  [join(root, "node_modules/tsx/dist/cli.mjs"), join(root, "src/worker-supervisor.ts")],
  {
    cwd: root,
    env: { ...process.env, SHORTS_DESK_ROOT: root },
    stdio: "inherit",
    windowsHide: true,
  },
);
child.on("exit", (code) => process.exit(code ?? 1));
child.on("error", () => process.exit(1));
