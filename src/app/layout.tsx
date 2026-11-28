import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import { DeskLocked } from "@/components/desk-locked";
import { DeskShell } from "@/components/desk-shell";
import { pageDesk } from "@/lib/shorts/access";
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

export default async function RootLayout({ children }: LayoutProps<"/">) {
  const desk = await pageDesk();
  return (
    <html lang="en" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="min-h-full">
        {desk ? <DeskShell viewerName={desk.name}>{children}</DeskShell> : <DeskLocked />}
      </body>
    </html>
  );
}
