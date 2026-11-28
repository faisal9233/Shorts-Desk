import type { Metadata } from "next";
import type { ReactNode } from "react";
import { Geist, Geist_Mono } from "next/font/google";
import { DeskLocked } from "@/components/desk-locked";
import { DeskShell } from "@/components/desk-shell";
import { LoginForm } from "@/components/login-form";
import { pageDesk } from "@/lib/shorts/access";
import { dashboardMode } from "@/lib/shorts/session";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Shorts Desk",
  description: "Local YouTube Shorts pilot. One channel, three videos a day, uploads locked.",
};

export const dynamic = "force-dynamic";

export default async function RootLayout({ children }: { children: ReactNode }) {
  const hosted = dashboardMode();
  const configured = Boolean(process.env.DASHBOARD_TOKEN && (process.env.TOKEN_SECRET || "").length >= 16);
  const desk = hosted && !configured ? null : await pageDesk();
  return (
    <html lang="en" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="min-h-full">
        {hosted && !configured ? (
          <HostMessage
            title="Dashboard sign-in is not configured"
            body="Set DASHBOARD_TOKEN and TOKEN_SECRET on the host. Neither value belongs in the repository."
          />
        ) : hosted && !desk ? (
          <HostMessage
            title="Shorts Desk"
            body="Enter the dashboard token from the host environment. This is not your Google password, and it is not stored in the page."
          >
            <LoginForm />
          </HostMessage>
        ) : desk ? (
          <DeskShell viewerName={desk.name} ephemeral={hosted}>
            {children}
          </DeskShell>
        ) : (
          <DeskLocked />
        )}
      </body>
    </html>
  );
}

function HostMessage({ title, body, children }: { title: string; body: string; children?: ReactNode }) {
  return (
    <div className="mx-auto max-w-lg px-6 py-24">
      <p className="text-xs uppercase tracking-[0.22em] text-accent">Shorts Desk</p>
      <h1 className="mt-3 text-3xl font-semibold tracking-tight">{title}</h1>
      <p className="mt-4 text-sm leading-6 text-muted">{body}</p>
      {children}
    </div>
  );
}
