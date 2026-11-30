import type { Hand } from "../lib/hand";
import { money, pct } from "../lib/format";
import { href } from "../lib/router";
import policyRiverV1 from "../data/policies/river_v1.json";

const POLICIES: Record<string, { source: string; source_note: string }> = {
  river_v1: policyRiverV1,
};

function actionLabel(key: string): string {
  const [verb, amount] = key.split("_");
  const word = verb.charAt(0).toUpperCase() + verb.slice(1);
  return amount ? `${word} ${money(Number(amount))}` : word;
}

export function PolicyPanel({ hand }: { hand: Hand }) {
  const taken = hand.history[hand.history.length - 1];
  const takenKey = taken.amount !== undefined ? `${taken.action}_${taken.amount}` : taken.action;
  const probs = Object.entries(hand.bot.action_probs).sort((a, b) => b[1] - a[1]);
  const policy = POLICIES[hand.policy_version];

  return (
    <section className="panel policy" aria-labelledby="policy-title">
      <h3 id="policy-title" className="micro">The bot's actual policy</h3>
      <p className="policy-lead">How often the bot takes each action in this spot, across every hand it could hold.</p>
      <ul className="policy-bars">
        {probs.map(([key, p]) => (
          <li key={key} className={`policy-row${key === takenKey ? " policy-row--taken" : ""}`}>
            <span className="policy-name">
              {actionLabel(key)}
              {key === takenKey ? <span className="policy-taken"> played</span> : null}
            </span>
            <span className="policy-track" role="img" aria-label={`${actionLabel(key)}: ${pct(p, 1)}`}>
              <span style={{ width: pct(p, 1) }} />
            </span>
            <span className="mono policy-pct">{pct(p, 1)}</span>
          </li>
        ))}
      </ul>
      <p className="policy-bluff">
        Of its <span className="mono">{money(hand.bet)}</span> bets, <span className="mono">{pct(hand.bot.bluff_frequency, 1)}</span> are bluffs.
      </p>
      <p className="policy-source">
        Policy <span className="mono">{hand.policy_version}</span>
        {policy ? <> · {policy.source}. {policy.source_note}</> : null}{" "}
        <a href={href(`/policies/${hand.policy_version}.json`)}>Read the policy file</a>.
      </p>
    </section>
  );
}
