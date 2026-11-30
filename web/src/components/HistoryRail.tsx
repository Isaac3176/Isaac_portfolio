import type { Hand } from "../lib/hand";
import { money } from "../lib/format";

const ACTOR = { bot: "Bot", hero: "You" } as const;

export function HistoryRail({ hand }: { hand: Hand }) {
  return (
    <section className="panel rail" aria-labelledby="history-title">
      <h2 id="history-title" className="micro">Hand history · #{hand.hand_id}</h2>
      <table className="history mono">
        <thead>
          <tr>
            <th scope="col">Street</th>
            <th scope="col">Actor</th>
            <th scope="col">Action</th>
          </tr>
        </thead>
        <tbody>
          {hand.history.map((a, i) => {
            const newStreet = i === 0 || hand.history[i - 1].street !== a.street;
            return (
              <tr key={i} className={newStreet && i > 0 ? "street-start" : undefined}>
                <td>{newStreet ? a.street : ""}</td>
                <td>{ACTOR[a.actor]}</td>
                <td>
                  {a.action}
                  {a.amount !== undefined ? " " + money(a.amount) : ""}
                </td>
              </tr>
            );
          })}
          <tr className="history-now">
            <td></td>
            <td>{ACTOR.hero}</td>
            <td>?</td>
          </tr>
        </tbody>
      </table>
      <p className="rail-foot">
        Amounts are each player's total for the street. Blinds are folded into the preflop numbers.
      </p>
    </section>
  );
}
