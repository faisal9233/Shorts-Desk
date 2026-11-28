import { headers } from "next/headers";
import { NextResponse } from "next/server";
import { getIdentity, requireIdentity, type VerifiedIdentity } from "../../../cursor/identity";
import { getStore, mediaDir, type DeskStage } from "./runtime";

const PRIVATE = { "cache-control": "private, no-store" };

export type DeskAccess = {
  identity: VerifiedIdentity;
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

export async function guardAction(request: Request) {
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
  const identity = await person(request);
  if (identity instanceof Response) return identity;
  return open(identity);
}

export async function pageDesk() {
  const identity = await getIdentity(await headers());
  if (!identity.verified || identity.kind !== "person") return null;
  return { ...open(identity), name: identity.name || "Signed in" };
}
