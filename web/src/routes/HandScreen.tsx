import { useEffect, useRef } from "react";
import type { Choice, Hand } from "../lib/hand";
import { API_URL } from "../lib/api";
import { money } from "../lib/format";
import { handLogBody, sendHand } from "../lib/log";
import { PrivacyNote } from "../components/PrivacyNote";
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
  // Decision time runs from when the Call/Fold buttons appear to the click.
  // Replay links never log: only a click does.
  const shownAt = useRef(0);
  useEffect(() => {
    if (choice === null) shownAt.current = performance.now();
  }, [choice, hand.hand_id]);

  const choose = (c: Choice) => {
    sendHand(API_URL, handLogBody(hand, c, performance.now() - shownAt.current));
    navigate(`/h/${hand.hand_id}?a=${c}`);
  };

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

          {API_URL ? <PrivacyNote /> : null}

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
