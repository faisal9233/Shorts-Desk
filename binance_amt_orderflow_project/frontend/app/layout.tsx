import type { Metadata } from "next";
import "./globals.css";
import { Nav, TopBar } from "@/components/Shell";

export const metadata: Metadata = {
  title: "AMT OrderFlow Pro — DEMO TRADING",
  description: "Auction Market Theory and order flow research with Binance USDⓈ-M Futures DEMO trading only.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="shell">
          <Nav />
          <main className="main">
            <TopBar />
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
