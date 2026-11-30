// BUILD.md §3.2, mirrored from engine/handhistory/ev.py. Do not improvise.
// ev.test.ts checks every slider step against the engine's own output.

export function callAmount(bet: number): number {
  return bet;
}

export function finalPot(potBeforeBet: number, bet: number): number {
  return potBeforeBet + bet + callAmount(bet);
}

export function breakevenEquity(potBeforeBet: number, bet: number): number {
  return callAmount(bet) / finalPot(potBeforeBet, bet);
}

export function evCall(equity: number, potBeforeBet: number, bet: number): number {
  return equity * (potBeforeBet + bet) - (1 - equity) * callAmount(bet);
}
