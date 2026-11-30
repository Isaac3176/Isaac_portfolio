import type { Choice, Hand } from "../lib/hand";
import { money } from "../lib/format";
import { navigate } from "../lib/router";
import { Explainer } from "../components/Explainer";
import { Felt } from "../components/Felt";
import { HistoryRail } from "../components/HistoryRail";
import { Inspector } from "../components/Inspector";
import { Result } from "../components/Result";

interface Props {
  hand: Hand;
  choice: Choice | null;
}

export function HandScreen({ hand, choice }: Props) {
  const choose = (c: Choice) => navigate(`/h/${hand.hand_id}?a=${c}`);

  return (
    <main id="main" className="page">
      <div className="hand-page">
        <div className="hand-main">
          <header className="intro">
            <p className="micro">Hand {hand.hand_id} · River</p>
            <h1 className="headline">You're facing a bet. Call or fold?</h1>
            <p className="invite">Play the river against my bot · 30 seconds</p>
          </header>

          <Felt hand={hand} />

          {choice === null ? (
            <div className="decision" role="group" aria-label="Your decision">
              <button type="button" className="btn btn--decision" onClick={() => choose("call")}>
                Call <span className="mono">{money(hand.bet)}</span>
              </button>
              <button type="button" className="btn btn--decision" onClick={() => choose("fold")}>
                Fold
              </button>
            </div>
          ) : (
            <Result hand={hand} choice={choice} />
          )}

          <Explainer hand={hand} />
        </div>

        <aside className="hand-side">
          <HistoryRail hand={hand} />
        </aside>
      </div>

      {choice !== null ? <Inspector hand={hand} /> : null}
    </main>
  );
}
