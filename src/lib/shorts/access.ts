import { headers } from "next/headers";
import { NextResponse } from "next/server";
import { getIdentity, requireIdentity, type VerifiedIdentity } from "../../../cursor/identity";
import { getStore, mediaDir, type DeskStage } from "./runtime";
import { dashboardMode, readCookie, SESSION_COOKIE, verifySession } from "./session";

const PRIVATE = { "cache-control": "private, no-store" };

export type DeskAccess = {
  identity: VerifiedIdentity | null;
  stage: DeskStage;
  store: ReturnType<typeof getStore>;
  media: string;
};

function stageOf(identity: VerifiedIdentity): DeskStage {
  return identity.stage === "preview" ? "preview" : "production";
}

function open(identity: VerifiedIdentity): DeskAccess {
  const stage = stageOf(identity);
  return { identity, stage, store: getStore(stage), media: mediaDir(stage) };
}

async function person(request: Request) {
  const identity = await requireIdentity(request);
  if (identity instanceof Response) return identity;
  if (identity.kind !== "person") {
    return NextResponse.json(
      { ok: false, message: "Open the desk in a browser while signed in." },
      { status: 403, headers: PRIVATE },
    );
  }
  return identity;
}

export function deskJson(body: unknown, status = 200) {
  return NextResponse.json(body, { status, headers: PRIVATE });
}

function hostedAccess(request: Request, mutate: boolean) {
  const secret = process.env.TOKEN_SECRET || "";
  const token = readCookie(request.headers.get("cookie"), SESSION_COOKIE);
  if (!process.env.DASHBOARD_TOKEN || secret.length < 16 || !verifySession(token, secret)) {
    return NextResponse.json({ ok: false, message: "Sign in to the desk." }, { status: 401, headers: PRIVATE });
  }
  if (mutate && request.headers.get("x-shorts-desk") !== "1") {
    return NextResponse.json(
      { ok: false, message: "This action has to come from the desk." },
      { status: 403, headers: PRIVATE },
    );
  }
  return openHost();
}

function openHost(): DeskAccess {
  return { identity: null, stage: "production", store: getStore("production"), media: mediaDir("production") };
}

export async function guardAction(request: Request) {
  if (dashboardMode()) return hostedAccess(request, true);
  const identity = await person(request);
  if (identity instanceof Response) return identity;
  if (request.headers.get("x-shorts-desk") !== "1") {
    return NextResponse.json(
      { ok: false, message: "This action has to come from the desk." },
      { status: 403, headers: PRIVATE },
    );
  }
  return open(identity);
}

export async function guardNavigation(request: Request) {
  if (dashboardMode()) return hostedAccess(request, false);
  const identity = await person(request);
  if (identity instanceof Response) return identity;
  if (request.headers.get("sec-fetch-site") === "cross-site") {
    return NextResponse.json(
      { ok: false, message: "Open YouTube connection from the Channels page." },
      { status: 403, headers: PRIVATE },
    );
  }
  return open(identity);
}

export async function guardRead(request: Request) {
  if (dashboardMode()) return hostedAccess(request, false);
  const identity = await person(request);
  if (identity instanceof Response) return identity;
  return open(identity);
}

export async function pageDesk() {
  if (dashboardMode()) {
    const secret = process.env.TOKEN_SECRET || "";
    const token = readCookie((await headers()).get("cookie"), SESSION_COOKIE);
    if (!process.env.DASHBOARD_TOKEN || secret.length < 16 || !verifySession(token, secret)) return null;
    return { ...openHost(), name: "Owner" };
  }
  const identity = await getIdentity(await headers());
  if (!identity.verified || identity.kind !== "person") return null;
  return { ...open(identity), name: identity.name || "Signed in" };
}
