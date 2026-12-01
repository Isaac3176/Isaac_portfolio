import { test } from "node:test";
import assert from "node:assert/strict";
import hand0001 from "../data/hand0001.json" with { type: "json" };
import type { Hand } from "./hand.ts";
import { handLogBody, sendHand } from "./log.ts";

const hand = hand0001 as Hand;

test("body carries the engine's values and the request contract's keys only", () => {
  const body = handLogBody(hand, "call", 6400.6);
  assert.deepEqual(Object.keys(body).sort(), ["action", "bot_bluff_frequency", "decision_ms", "hand_id", "hero_shown"]);
  assert.equal(body.decision_ms, 6401);
  assert.equal(body.bot_bluff_frequency, hand.bot.bluff_frequency);
  assert.deepEqual(body.hero_shown, hand.hero);
});

test("no API configured: nothing is sent", () => {
  let calls = 0;
  sendHand(undefined, handLogBody(hand, "fold", 3000), (() => { calls++; return Promise.resolve(new Response()); }) as typeof fetch);
  assert.equal(calls, 0);
});

test("posts JSON to /hands", () => {
  let seen: [string, RequestInit | undefined] | null = null;
  const fake = ((url: string, init?: RequestInit) => { seen = [url, init]; return Promise.resolve(new Response()); }) as typeof fetch;
  sendHand("https://api.example/", handLogBody(hand, "call", 5000), fake);
  assert.ok(seen);
  const [url, init] = seen as [string, RequestInit];
  assert.equal(url, "https://api.example/hands");
  assert.equal(init.method, "POST");
  assert.equal(JSON.parse(init.body as string).action, "call");
});

test("a dead API never throws into the page", async () => {
  const rejecting = (() => Promise.reject(new TypeError("Failed to fetch"))) as typeof fetch;
  const throwing = (() => { throw new Error("blocked"); }) as typeof fetch;
  assert.doesNotThrow(() => sendHand("https://down.example", handLogBody(hand, "call", 5000), rejecting));
  assert.doesNotThrow(() => sendHand("https://down.example", handLogBody(hand, "call", 5000), throwing));
  await new Promise((r) => setTimeout(r, 0)); // an unhandled rejection would fail the run here
});
