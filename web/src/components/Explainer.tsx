import type { Hand } from "../lib/hand";
import { breakevenEquity, finalPot } from "../lib/ev";
import { money, pct } from "../lib/format";

// The load-bearing panel for visitors who don't play (DESIGN.md §4):
// arithmetic first, vocabulary second.
export function Explainer({ hand }: { hand: Hand }) {
  const win = hand.pot_before_bet + hand.bet;
  const pot = finalPot(hand.pot_before_bet, hand.bet);
  const be = breakevenEquity(hand.pot_before_bet, hand.bet);
  return (
    <section className="panel explainer" aria-labelledby="explainer-title">
      <h2 id="explainer-title" className="micro">Don't play poker?</h2>
      <p className="explainer-lead">
        You're paying <span className="mono">{money(hand.bet)}</span> to win{" "}
        <span className="mono">{money(win)}</span>.
      </p>
      <ol className="explainer-steps">
        <li>
          If you call, the pot becomes <span className="mono">{money(pot)}</span>, and{" "}
          <span className="mono">{money(hand.bet)}</span> of it is yours, which is{" "}
          <span className="mono">{pct(be)}</span>.
        </li>
        <li>
          So calling makes money if you win more than <span className="mono">{pct(be)}</span> of the time.
        </li>
        <li>
          Your hand beats every bluff and loses to every real hand the bot bets, so the only question is how
          often it is bluffing.
        </li>
      </ol>
    </section>
  );
}
