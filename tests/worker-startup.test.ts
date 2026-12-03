import { spawn, spawnSync } from "child_process";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from "fs";
import { createServer } from "https";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { acquireWorkerLock } from "../src/lib/shorts/worker-lock";
import { runDeskLoop } from "../src/lib/shorts/worker-loop";

const dirs: string[] = [];

function tempDir() {
  const dir = mkdtempSync(join(tmpdir(), "shorts-worker-"));
  dirs.push(dir);
  return dir;
}

afterEach(() => {
  while (dirs.length) rmSync(dirs.pop() as string, { recursive: true, force: true });
});

describe("worker startup", () => {
  it("refuses a second copy and reclaims a lock after the owner exits", async () => {
    const dir = tempDir();
    const path = join(dir, "worker.lock");
    const first = acquireWorkerLock(path);
    const second = acquireWorkerLock(path);
    expect(second).toEqual({ busy: true });
    if ("release" in first) first.release();
    const third = acquireWorkerLock(path);
    expect("release" in third).toBe(true);
    if ("release" in third) third.release();

    const child = spawn(process.execPath, ["-e", "setInterval(() => {}, 1000)"], { stdio: "ignore" });
    await new Promise<void>((resolve) => child.once("spawn", resolve));
    writeFileSync(path, String(child.pid));
    expect(acquireWorkerLock(path)).toEqual({ busy: true });
    child.kill();
    await new Promise<void>((resolve) => child.once("exit", resolve));
    const reclaimed = acquireWorkerLock(path);
    expect("release" in reclaimed).toBe(true);
    if ("release" in reclaimed) reclaimed.release();
  });

  it("keeps polling when the desk cannot be reached and does not upload or print the token", async () => {
    const token = "desk-worker-token-ok";
    const messages: string[] = [];
    const waits: number[] = [];
    let uploads = 0;
    let calls = 0;
    await runDeskLoop({
      deskUrl: "https://shorts-desk.example",
      token,
      continueLoop: () => true,
      maxCycles: 3,
      sleep: async (ms) => {
        waits.push(ms);
      },
      onMessage: (message) => messages.push(message),
      uploadLocal: async () => {
        uploads += 1;
        return { ok: false, error: "should not upload" };
      },
      poll: async () => {
        calls += 1;
        if (calls < 3) throw new Error(`connect ECONNREFUSED ${token}`);
        return { ok: true, message: "No job is waiting. The worker stayed idle." };
      },
      renderJob: async () => ({ ok: true, message: "unused" }),
    });
    expect(calls).toBe(3);
    expect(uploads).toBe(0);
    expect(waits).toEqual([40_000, 80_000]);
    expect(messages.join("\n")).not.toContain(token);
    expect(messages.at(-1)).toContain("No job is waiting");
  });

  it("stops a second worker process before it contacts the desk", async () => {
    const dir = tempDir();
    const lock = join(dir, "worker.lock");
    const holder = spawn(process.execPath, ["-e", "setInterval(() => {}, 1000)"], { stdio: "ignore" });
    await new Promise<void>((resolve) => holder.once("spawn", resolve));
    writeFileSync(lock, String(holder.pid));
    const token = "desk-worker-token-ok";
    const worker = spawn(process.execPath, [join("node_modules", "tsx", "dist", "cli.mjs"), "src/worker.ts"], {
      env: { ...process.env, DESK_URL: "https://shorts-desk.example", WORKER_TOKEN: token, WORKER_LOOP: "1", SHORTS_WORKER_LOCK: lock },
      stdio: ["ignore", "pipe", "pipe"],
    });
    let output = "";
    worker.stdout?.on("data", (chunk) => {
      output += String(chunk);
    });
    worker.stderr?.on("data", (chunk) => {
      output += String(chunk);
    });
    const code = await new Promise<number | null>((resolve) => worker.once("exit", resolve));
    holder.kill();
    expect(code).toBe(0);
    expect(output).toContain("A second copy was not started.");
    expect(output).not.toContain(token);
  });

  it("names the missing self-update module imported by the supervisor", async () => {
    const root = tempDir();
    mkdirSync(join(root, "src", "lib", "shorts"), { recursive: true });
    copyFileSync("src/worker-supervisor.ts", join(root, "src", "worker-supervisor.ts"));
    copyFileSync("src/lib/shorts/worker-supervisor.ts", join(root, "src", "lib", "shorts", "worker-supervisor.ts"));
    copyFileSync("src/lib/shorts/env-file.ts", join(root, "src", "lib", "shorts", "env-file.ts"));
    symlinkSync(join(process.cwd(), "node_modules"), join(root, "node_modules"));
    symlinkSync(join(process.cwd(), "package.json"), join(root, "package.json"));
    const child = spawn(process.execPath, [join(root, "node_modules", "tsx", "dist", "cli.mjs"), join(root, "src", "worker-supervisor.ts")], {
      cwd: root,
      env: { ...process.env, SHORTS_DESK_ROOT: root },
      stdio: ["ignore", "pipe", "pipe"],
    });
    let output = "";
    child.stdout?.on("data", (chunk) => {
      output += String(chunk);
    });
    child.stderr?.on("data", (chunk) => {
      output += String(chunk);
    });
    const code = await new Promise<number | null>((resolve) => child.once("exit", resolve));
    expect(code).toBe(1);
    expect(output).toContain("Cannot find module './self-update'");
    expect(output).toContain("MODULE_NOT_FOUND");
    expect(output).toContain(join("src", "lib", "shorts", "worker-supervisor.ts"));
    expect(output).toContain(join("src", "worker-supervisor.ts"));
  });

  it("names a missing entry file instead of reporting a generic module error", async () => {
    const dir = tempDir();
    const child = spawn(process.execPath, [join("scripts", "run-worker.mjs")], {
      env: { ...process.env, SHORTS_DESK_ROOT: dir },
      stdio: ["ignore", "pipe", "pipe"],
    });
    let output = "";
    child.stdout?.on("data", (chunk) => {
      output += String(chunk);
    });
    child.stderr?.on("data", (chunk) => {
      output += String(chunk);
    });
    const code = await new Promise<number | null>((resolve) => child.once("exit", resolve));
    expect(code).toBe(2);
    expect(output).toContain("ERR_MODULE_NOT_FOUND src/worker-supervisor.ts");
    expect(output).toContain(join(dir, "src", "worker-supervisor.ts"));
  });

  it("starts from a folder path with spaces and checks in", async () => {
    const parent = tempDir();
    const root = join(parent, "Shorts Desk");
    mkdirSync(root);
    for (const name of ["src", "scripts", "node_modules", "package.json", "tsconfig.json"]) {
      symlinkSync(join(process.cwd(), name), join(root, name));
    }
    const certDir = join(parent, "cert");
    mkdirSync(certDir);
    const key = join(certDir, "key.pem");
    const cert = join(certDir, "cert.pem");
    const issued = spawnSync("openssl", ["req", "-x509", "-newkey", "rsa:2048", "-keyout", key, "-out", cert, "-days", "1", "-nodes", "-subj", "/CN=127.0.0.1"], { encoding: "utf8" });
    expect(issued.status).toBe(0);
    const requests: string[] = [];
    const server = createServer({ key: readFileSync(key), cert: readFileSync(cert) }, (request, response) => {
      requests.push(request.url || "");
      response.writeHead(200, { "content-type": "application/json" });
      response.end(JSON.stringify({ ok: true, jobs: [] }));
    });
    await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", () => resolve()));
    const address = server.address();
    if (!address || typeof address === "string") throw new Error("The check-in server did not bind.");
    const token = "desk-worker-token-ok";
    const child = spawn(process.execPath, [join(root, "scripts", "run-worker.mjs")], {
      cwd: root,
      env: {
        ...process.env,
        SHORTS_DESK_ROOT: root,
        DESK_URL: `https://127.0.0.1:${address.port}`,
        WORKER_TOKEN: token,
        WORKER_LOOP: "1",
        NODE_TLS_REJECT_UNAUTHORIZED: "0",
      },
      stdio: ["ignore", "pipe", "pipe"],
    });
    let output = "";
    const exited = new Promise<number | null>((resolve) => child.once("exit", resolve));
    child.stdout?.on("data", (chunk) => {
      output += String(chunk);
    });
    child.stderr?.on("data", (chunk) => {
      output += String(chunk);
    });
    const deadline = Date.now() + 20_000;
    while (Date.now() < deadline && !(requests.includes("/api/worker/heartbeat") && requests.includes("/api/worker/jobs")) && child.exitCode === null) {
      await new Promise((resolve) => setTimeout(resolve, 200));
    }
    const running = child.exitCode === null;
    if (running) child.kill("SIGTERM");
    await Promise.race([exited, new Promise((resolve) => setTimeout(resolve, 5_000))]);
    await new Promise<void>((resolve) => server.close(() => resolve()));
    expect(running).toBe(true);
    expect(requests).toContain("/api/worker/heartbeat");
    expect(requests).toContain("/api/worker/jobs");
    expect(output).not.toContain("ERR_MODULE_NOT_FOUND");
    expect(output).not.toContain(token);
  });

  it("registers one hidden logon task and does not print the token", () => {
    const install = readFileSync("scripts/register-worker-task.ps1", "utf8");
    const startup = readFileSync("scripts/install-worker-startup.ps1", "utf8");
    const service = readFileSync("scripts/worker-service.ps1", "utf8");
    expect(install).toContain("LogonTrigger");
    expect(install).toContain("-AtLogOn");
    expect(install).toContain("IgnoreNew");
    expect(install).toContain("AllowStartIfOnBatteries");
    expect(install).toContain("DontStopIfGoingOnBatteries");
    expect(install).toContain("ExecutionTimeLimit");
    expect(install).toContain("EncodedCommand");
    expect(install).toContain("Worker process stopped with code");
    expect(install).not.toContain("-WindowStyle Hidden");
    expect(install).toContain('"/Query"');
    expect(startup).toContain("The startup task ShortsDeskWorker was not registered");
    expect(startup).toContain("confirm-update-source.ts");
    expect(startup).not.toContain("& npx");
    expect(readFileSync("scripts/install-laptop.ps1", "utf8")).not.toContain("install-worker-startup.ps1");
    expect(startup).toContain("^https://[^/\\s@?#]+/?$");
    expect(install).not.toContain("Write-Host $token");
    expect(install).not.toContain("Write-Host $desk");
    expect(install).not.toContain("upload_armed");
    expect(service).not.toContain("WORKER_TOKEN");
    expect(service).toContain("worker.log");
    expect(service).toContain("worker-supervisor.ts");
  });
});
