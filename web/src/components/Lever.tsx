import { useId, useState } from "react";
import type { Hand } from "../lib/hand";
import { breakevenEquity } from "../lib/ev";
import { money, pct, signedMoney } from "../lib/format";
import { SLIDER } from "../lib/spec";
import { verdictAt } from "../lib/verdict";

// The memorable five seconds: drag bluff frequency across breakeven and
// watch the verdict flip. Equity == bluff frequency because the hero beats
// only bluffs (asserted in engine/tests/test_ev_fixture.py).
export function Lever({ hand }: { hand: Hand }) {
  const botPct = Math.round(hand.bot.bluff_frequency * 100);
  const [value, setValue] = useState(Math.min(SLIDER.max, Math.max(SLIDER.min, botPct)));
  const id = useId();
  const be = breakevenEquity(hand.pot_before_bet, hand.bet);
  const { ev, profitable } = verdictAt(value, hand.pot_before_bet, hand.bet);
  const at = (p: number) => `${((p - SLIDER.min) / (SLIDER.max - SLIDER.min)) * 100}%`;

  return (
    <section className="panel lever" aria-labelledby={`${id}-title`}>
      <h3 id={`${id}-title`} className="micro">The lever</h3>
      <label htmlFor={id} className="lever-label">
        If the bot bluffs this often with its <span className="mono">{money(hand.bet)}</span> bet
      </label>

      <div className="lever-scale">
        <span className="mono lever-end">{SLIDER.min}%</span>
        <output htmlFor={id} className="mono lever-value">
          {value}%
        </output>
        <span className="mono lever-end">{SLIDER.max}%</span>
      </div>
      <input
        id={id}
        type="range"
        className="lever-input"
        min={SLIDER.min}
        max={SLIDER.max}
        step={SLIDER.step}
        value={value}
        aria-valuetext={`${value}% bluffs, calling ${profitable ? "earns" : "loses"} ${money(Math.abs(ev))}`}
        onChange={(e) => setValue(Number(e.target.value))}
      />
      <div className="lever-marks" aria-hidden="true">
        <span className="lever-mark" style={{ left: at(be * 100) }}>
          breakeven <span className="mono">{pct(be)}</span>
        </span>
        <span className="lever-mark lever-mark--bot" style={{ left: at(botPct) }}>
          bot <span className="mono">{pct(hand.bot.bluff_frequency, 1)}</span>
        </span>
      </div>

      <div className={`verdict ${profitable ? "verdict--pos" : "verdict--neg"}`} aria-live="polite">
        <p className="verdict-kicker mono">
          {profitable ? "Calling is profitable" : ev === 0 ? "Calling breaks even" : "Calling loses money"}
        </p>
        <p className="verdict-ev mono">{signedMoney(ev)}</p>
        <p className="verdict-copy">
          {profitable
            ? `Above ${pct(be)} bluffs, the ${money(hand.pot_before_bet + hand.bet)} you win from bluffs outweighs the ${money(hand.bet)} you lose to real hands.`
            : ev === 0
              ? `At exactly ${pct(be)} bluffs, what you win and what you lose cancel out.`
              : `Below ${pct(be)} bluffs, you lose ${money(hand.bet)} too often for the occasional ${money(hand.pot_before_bet + hand.bet)} to cover it.`}
        </p>
      </div>
    </section>
  );
}
