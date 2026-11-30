import { useEffect, useRef, useState } from "react";
import type { Choice, Hand } from "../lib/hand";
import { breakevenEquity, evCall } from "../lib/ev";
import { money, pct, signedMoney } from "../lib/format";
import { href, navigate } from "../lib/router";

interface Props {
  hand: Hand;
  choice: Choice;
}

export function Result({ hand, choice }: Props) {
  const bluff = hand.bot.bluff_frequency;
  const be = breakevenEquity(hand.pot_before_bet, hand.bet);
  const ev = evCall(bluff, hand.pot_before_bet, hand.bet);
  const callingWins = ev > 0;
  const good = choice === "call" ? callingWins : !callingWins;
  const headingRef = useRef<HTMLHeadingElement>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    headingRef.current?.focus();
  }, [choice]);

  const replayPath = `/h/${hand.hand_id}?a=${choice}`;

  async function copyLink() {
    const url = window.location.origin + href(replayPath);
    try {
      await navigator.clipboard.writeText(url);
      setCopied(true);
    } catch {
      window.prompt("Copy this link", url);
    }
  }

  return (
    <section className={`panel result ${callingWins ? "result--pos" : "result--neg"}`} aria-labelledby="result-title">
      <p className="micro result-kicker">
        {choice === "call" ? `You called ${money(hand.bet)}` : "You folded"} ·{" "}
        {callingWins ? "Calling is profitable" : "Calling loses money"}
      </p>
      <h2 id="result-title" ref={headingRef} tabIndex={-1} className="result-title">
        {choice === "call"
          ? good
            ? "You called, and calling was right."
            : "You called, and calling loses money here."
          : good
            ? "You folded, and folding was right."
            : "You folded, and folding gave up money."}
      </h2>
      <p className="result-ev mono">
        {signedMoney(ev)} <span className="result-ev-unit">average per call</span>
      </p>
      <p className="result-body">
        The bot bluffs with this bet <span className="mono">{pct(bluff, 1)}</span> of the time and you needed{" "}
        <span className="mono">{pct(be)}</span>: calling wins <span className="mono">{money(hand.pot_before_bet + hand.bet)}</span>{" "}
        against a bluff and loses <span className="mono">{money(hand.bet)}</span> otherwise.
      </p>
      <p className="result-note">
        There's no showdown. The bot's cards aren't fixed, so your choice is scored against every hand it would
        bet here.
      </p>
      <div className="result-actions">
        <a className="btn btn--primary" href="#inspector">
          See what the bot thought you had
        </a>
        <button type="button" className="btn btn--ghost" onClick={copyLink}>
          {copied ? "Link copied" : "Copy link to this replay"}
        </button>
        <a
          className="btn btn--ghost"
          href={href("/")}
          onClick={(e) => {
            e.preventDefault();
            navigate("/");
          }}
        >
          Play it again
        </a>
      </div>
    </section>
  );
}
