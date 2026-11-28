import { execSync } from "child_process";
import { createServer } from "http";
import { describe, expect, it } from "vitest";
import { parseEnv, serializeEnv } from "../src/lib/shorts/env-file";
import { checkWorkerConnection, redactSecret, validateDeskUrl, workerEnv } from "../src/lib/shorts/worker-setup";

describe("worker environment", () => {
  it("keeps the dashboard on https and out of the query string", () => {
    expect(validateDeskUrl("https://shorts-desk.onrender.com/").ok).toBe(true);
    expect(validateDeskUrl("http://shorts-desk.onrender.com").ok).toBe(false);
    expect(validateDeskUrl("https://user:token@shorts-desk.onrender.com").ok).toBe(false);
    expect(validateDeskUrl("https://shorts-desk.onrender.com/?token=secret").ok).toBe(false);
  });

  it("writes the worker values without dropping the template or printing the token", () => {
    const template = "DESK_URL=\nWORKER_TOKEN=\nWORKER_LOOP=\nSHORTS_PYTHON=python3\n";
    const values = workerEnv({
      template,
      existing: "GOOGLE_CLIENT_ID=\n",
      deskUrl: "https://shorts-desk.onrender.com",
      token: "worker-token-value",
      python: "py -3",
    });
    const text = serializeEnv(values, template);
    expect(text).toContain("DESK_URL=https://shorts-desk.onrender.com");
    expect(text).toContain("WORKER_LOOP=1");
    expect(parseEnv(text).SHORTS_PYTHON).toBe("py -3");
    expect(parseEnv(text).WORKER_TOKEN).toBe("worker-token-value");
    expect(redactSecret(`failed ${values.WORKER_TOKEN}`, values.WORKER_TOKEN)).toBe("failed [redacted]");
  });

  it("accepts a heartbeat and does not echo the token", async () => {
    const token = "worker-token-value";
    const server = createServer((request, response) => {
      const header = request.headers.authorization || "";
      response.statusCode = header === `Bearer ${token}` ? 200 : 401;
      response.end(JSON.stringify({ ok: response.statusCode === 200, echo: header }));
    });
    await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
    const address = server.address();
    if (!address || typeof address === "string") throw new Error("no port");
    const result = await checkWorkerConnection({
      deskUrl: "https://shorts-desk.onrender.com",
      token,
      ffmpeg: true,
      espeak: true,
      fetchImpl: async (url, init) => {
        expect(String(url)).toBe("https://shorts-desk.onrender.com/api/worker/heartbeat");
        const response = await fetch(`http://127.0.0.1:${address.port}/api/worker/heartbeat`, init);
        return response;
      },
    });
    server.close();
    expect(result.ok).toBe(true);
    expect(result.message).not.toContain(token);
  });

  it("leaves .env untracked", () => {
    expect(execSync("git check-ignore .env", { encoding: "utf8" }).trim()).toBe(".env");
  });
});
