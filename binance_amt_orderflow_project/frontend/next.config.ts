import path from "path";
import type { NextConfig } from "next";

// The browser only ever talks to this Next.js server. /api/* is proxied to the local
// FastAPI backend (127.0.0.1), so the backend needs no CORS and is never exposed.
const apiPort = process.env.BAMT_API_PORT || "8000";

const nextConfig: NextConfig = {
  // This app lives inside a larger repository; pin the root so Turbopack does not pick the parent lockfile.
  turbopack: { root: path.join(__dirname) },
  async rewrites() {
    return [{ source: "/api/:path*", destination: `http://127.0.0.1:${apiPort}/api/:path*` }];
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Frame-Options", value: "DENY" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "no-referrer" },
        ],
      },
    ];
  },
};

export default nextConfig;
