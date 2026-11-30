import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { breakevenEquity, evCall } from "./ev.ts";

const hand = JSON.parse(readFileSync(new URL("../data/hand0001.json", import.meta.url), "utf8"));
const golden = JSON.parse(readFileSync(new URL("../data/ev_golden.json", import.meta.url), "utf8"));

test("breakeven matches the engine", () => {
  assert.equal(breakevenEquity(hand.pot_before_bet, hand.bet), golden.breakeven_equity);
  assert.equal(breakevenEquity(hand.pot_before_bet, hand.bet), 0.25);
});

test("EV at every slider step matches the engine", () => {
  for (const [pct, value] of Object.entries(golden.ev_call_by_percent)) {
    assert.equal(evCall(Number(pct) / 100, hand.pot_before_bet, hand.bet), value, `at ${pct}%`);
  }
});

test("EV at 31% equals the engine's value", () => {
  assert.equal(evCall(0.31, hand.pot_before_bet, hand.bet), golden.ev_call_by_percent["31"]);
});

test("EV at breakeven is exactly zero", () => {
  assert.equal(evCall(0.25, hand.pot_before_bet, hand.bet), 0);
});
