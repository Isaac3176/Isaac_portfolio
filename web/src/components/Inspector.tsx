import type { Hand } from "../lib/hand";
import { classKey } from "../lib/cards";
import { EvidenceRail } from "./EvidenceRail";
import { Lever } from "./Lever";
import { PolicyPanel } from "./PolicyPanel";
import { RangeGrid } from "./RangeGrid";

export function Inspector({ hand }: { hand: Hand }) {
  return (
    <section id="inspector" className="inspector" aria-labelledby="inspector-title">
      <header className="inspector-head">
        <p className="micro">Decision inspector</p>
        <h2 id="inspector-title" className="headline">What the bot thought you had</h2>
        <p className="body">
          Every number below is computed by the engine from the hand file and the bot's policy file.
        </p>
      </header>

      <div className="inspector-top">
        <section className="panel" aria-labelledby="range-title">
          <h3 id="range-title" className="micro">Your range, as the bot sees it</h3>
          <RangeGrid weights={hand.bot.hero_range} initialKey={classKey(hand.hero)} initialLabel="your actual hand" />
        </section>
        <EvidenceRail evidence={hand.bot.range_evidence} />
      </div>

      <div className="inspector-bottom">
        <Lever hand={hand} />
        <PolicyPanel hand={hand} />
      </div>
    </section>
  );
}
