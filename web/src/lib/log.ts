import type { Choice, Hand } from "./hand.ts";

// Fire-and-forget logging to the Cycle 3 API. Nothing here may throw, block
// the page, or surface an error: if the API is down the site plays the same.

export interface HandLog {
  hand_id: string;
  action: Choice;
  decision_ms: number;
  bot_bluff_frequency: number;
  hero_shown: string[];
}

export function handLogBody(hand: Hand, action: Choice, decisionMs: number): HandLog {
  return {
    hand_id: hand.hand_id,
    action,
    decision_ms: Math.max(0, Math.round(decisionMs)),
    bot_bluff_frequency: hand.bot.bluff_frequency,
    hero_shown: [...hand.hero],
  };
}

export function sendHand(apiUrl: string | undefined, body: HandLog, fetchImpl: typeof fetch = fetch): void {
  if (!apiUrl) return;
  try {
    fetchImpl(apiUrl.replace(/\/+$/, "") + "/hands", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      keepalive: true,
    }).catch(() => {});
  } catch {
    // fetch itself threw (no network stack, blocked by an extension): ignore.
  }
}
