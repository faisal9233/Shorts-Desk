import { NextResponse } from "next/server";
import { pythonEngine } from "@/lib/shorts/engine";
import { getStore, mediaDir } from "@/lib/shorts/runtime";
import { runDueJobs } from "@/lib/shorts/scheduler";

export async function POST() {
  const result = await runDueJobs(getStore(), pythonEngine(), mediaDir());
  return NextResponse.json(result);
}
