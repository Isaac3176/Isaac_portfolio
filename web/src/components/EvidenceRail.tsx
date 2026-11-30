import type { Evidence } from "../lib/hand";
import { pct } from "../lib/format";

// DESIGN.md §7: label left, delta right in mono, a bar of the share
// *retained* (shorter = bigger narrowing), then one sentence.
export function EvidenceRail({ evidence }: { evidence: Evidence[] }) {
  const rows = [...evidence].sort((a, b) => a.action_index - b.action_index);
  return (
    <section className="panel evidence" aria-labelledby="evidence-title">
      <h3 id="evidence-title" className="micro">What narrowed it</h3>
      <ol className="evidence-list">
        {rows.map((e) => (
          <li key={e.action_index} className="evidence-row">
            <div className="evidence-head">
              <span className="evidence-label">{e.label}</span>
              <span className="mono evidence-delta">−{pct(1 - e.range_retained, 1)} of range</span>
            </div>
            <div
              className="evidence-bar"
              role="img"
              aria-label={`Kept ${pct(e.range_retained, 1)} of the range`}
            >
              <span style={{ width: pct(e.range_retained, 1) }} />
            </div>
            <p className="evidence-note">
              Kept <span className="mono">{pct(e.range_retained, 1)}</span>. {e.note}
            </p>
          </li>
        ))}
      </ol>
    </section>
  );
}
