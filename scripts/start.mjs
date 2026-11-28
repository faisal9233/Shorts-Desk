import { spawn } from "node:child_process";

const port = process.env.PORT && /^\d+$/.test(process.env.PORT) ? process.env.PORT : "4721";
const child = spawn(process.execPath, ["node_modules/next/dist/bin/next", "start", "-H", "0.0.0.0", "-p", port], {
  stdio: "inherit",
});
child.on("exit", (code) => process.exit(code ?? 1));
