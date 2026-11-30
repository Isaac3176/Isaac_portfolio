import type { Hand } from "../lib/hand";
import { money } from "../lib/format";
import { PlayingCard } from "./PlayingCard";

export function Felt({ hand }: { hand: Hand }) {
  const riverIndex = hand.board.length - 1;
  return (
    <section className="felt" aria-label="The table">
      <div className="felt-row">
        <div>
          <p className="felt-label">Board</p>
          <div className="card-row">
            {hand.board.map((c, i) => (
              <PlayingCard key={c} code={c} size="board" highlight={i === riverIndex} />
            ))}
          </div>
        </div>
        <dl className="felt-figures">
          <div>
            <dt>Pot</dt>
            <dd className="mono">{money(hand.pot_before_bet)}</dd>
          </div>
          <div>
            <dt>Bot bets</dt>
            <dd className="mono felt-bet">{money(hand.bet)}</dd>
          </div>
        </dl>
      </div>
      <div className="felt-row felt-row--hero">
        <div>
          <p className="felt-label">Your hand</p>
          <div className="card-row">
            {hand.hero.map((c) => (
              <PlayingCard key={c} code={c} size="hole" />
            ))}
          </div>
        </div>
        <dl className="felt-figures">
          <div>
            <dt>Behind</dt>
            <dd className="mono">{money(hand.effective_stack)}</dd>
          </div>
        </dl>
      </div>
    </section>
  );
}
