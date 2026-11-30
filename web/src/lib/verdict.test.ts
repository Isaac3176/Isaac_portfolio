import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { verdictAt } from "./verdict.ts";
import { SLIDER } from "./spec.ts";

const hand = JSON.parse(readFileSync(new URL("../data/hand0001.json", import.meta.url), "utf8"));
const golden = JSON.parse(readFileSync(new URL("../data/ev_golden.json", import.meta.url), "utf8"));

test("dragging the slider end to end flips the verdict exactly once, just past 25%", () => {
  const states: boolean[] = [];
  for (let p = SLIDER.min; p <= SLIDER.max; p += SLIDER.step) {
    states.push(verdictAt(p, hand.pot_before_bet, hand.bet).profitable);
  }
  const flips = states.filter((s, i) => i > 0 && s !== states[i - 1]).length;
  assert.equal(flips, 1);
  assert.equal(states.indexOf(true), 26 - SLIDER.min);
  assert.equal(verdictAt(25, hand.pot_before_bet, hand.bet).ev, 0);
});

test("readout at 31% equals the engine's value at 31%", () => {
  assert.equal(verdictAt(31, hand.pot_before_bet, hand.bet).ev, golden.ev_call_by_percent["31"]);
});

test("slider domain matches the engine's golden table", () => {
  const keys = Object.keys(golden.ev_call_by_percent).map(Number);
  assert.equal(Math.min(...keys), SLIDER.min);
  assert.equal(Math.max(...keys), SLIDER.max);
});
