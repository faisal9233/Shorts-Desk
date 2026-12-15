import path from "path";
import type { NextConfig } from "next";

// The browser only ever talks to this Next.js server. /api/* is proxied to the local
// FastAPI backend (127.0.0.1), so the backend needs no CORS and is never exposed.
const apiPort = process.env.BAMT_API_PORT || "8000";
// Container/hosted build (see ../Dockerfile): self-contained server.js, served over HTTPS by the host.
const hosted = process.env.BAMT_STANDALONE === "1";

const securityHeaders = [
  { key: "X-Frame-Options", value: "DENY" },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "no-referrer" },
  ...(hosted ? [{ key: "Strict-Transport-Security", value: "max-age=31536000" }] : []),
];

const nextConfig: NextConfig = {
  // This app lives inside a larger repository; pin the root so Turbopack does not pick the parent lockfile.
  turbopack: { root: path.join(__dirname) },
  ...(hosted ? { output: "standalone" as const, outputFileTracingRoot: path.join(__dirname) } : {}),
  async rewrites() {
    return [{ source: "/api/:path*", destination: `http://127.0.0.1:${apiPort}/api/:path*` }];
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: securityHeaders,
      },
    ];
  },
};

export default nextConfig;
