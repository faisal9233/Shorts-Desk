import { DEFAULT_DAILY_QUOTA, UPLOAD_QUOTA_COST } from "./types";

export type PublishGateInput = {
  qualityPassed: boolean;
  oauthConnected: boolean;
  uploadArmed: boolean;
  quotaUsed: number;
  quotaLimit?: number;
  publishedToday: number;
  dailyTarget: number;
  channelActive: boolean;
  fileReady: boolean;
};

export function publishingDecision(input: PublishGateInput) {
  const limit = input.quotaLimit ?? DEFAULT_DAILY_QUOTA;
  const remaining = limit - input.quotaUsed;
  if (!input.channelActive) return block("The channel is not the active pilot.");
  if (!input.fileReady) return block("There is no validated video file to publish.");
  if (!input.qualityPassed) return block("Quality checks have not passed. Publishing stays blocked.");
  if (!input.oauthConnected) return block("YouTube OAuth is not complete. No upload was attempted and no password is stored.");
  if (!input.uploadArmed) return block("Uploads are locked. Arm publishing only after you have reviewed a passed Short.");
  if (input.publishedToday >= input.dailyTarget) {
    return block(`Daily target reached. ${input.publishedToday} of ${input.dailyTarget} Shorts were published for this Singapore day. The count resets at midnight Singapore time.`);
  }
  if (remaining < UPLOAD_QUOTA_COST) {
    return block(`YouTube quota has ${remaining} units left. An upload costs ${UPLOAD_QUOTA_COST}. Publishing is paused.`);
  }
  return { allow: true as const, quotaCost: UPLOAD_QUOTA_COST };
}

function block(reason: string) {
  return { allow: false as const, reason, quotaCost: 0 };
}

export function quotaFailure(message: string) {
  return /quota|rateLimitExceeded|uploadLimitExceeded/i.test(message);
}
