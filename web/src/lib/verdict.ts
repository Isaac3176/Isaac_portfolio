import { evCall } from "./ev.ts";

export interface Verdict {
  ev: number;
  profitable: boolean;
}

/** Verdict for a bluff frequency given in whole percent (the slider's unit). */
export function verdictAt(percent: number, potBeforeBet: number, bet: number): Verdict {
  const ev = evCall(percent / 100, potBeforeBet, bet);
  return { ev, profitable: ev > 0 };
}
