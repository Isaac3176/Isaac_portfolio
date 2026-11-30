import { useRef, useState, type KeyboardEvent } from "react";
import { pct } from "../lib/format";
import { GRID_RANKS, RANGE_DARK_TEXT_ABOVE, RANGE_EMPTY_BELOW } from "../lib/spec";

const N = GRID_RANKS.length;

function classAt(row: number, col: number): string {
  const hi = GRID_RANKS[row];
  const lo = GRID_RANKS[col];
  if (row === col) return hi + lo;
  return row < col ? hi + lo + "s" : lo + hi + "o";
}

function describe(key: string): string {
  if (key.length === 2) return "pocket pair";
  return key.endsWith("s") ? "suited" : "offsuit";
}

interface Props {
  weights: Record<string, number>;
  /** Cell to select first: the hand the visitor actually holds. */
  initialKey: string;
  initialLabel: string;
}

// 13x13 grid with a roving tabindex: one tab stop, arrow keys move between
// cells, and the focused cell's weight is spelled out below the grid.
export function RangeGrid({ weights, initialKey, initialLabel }: Props) {
  const start = (() => {
    for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (classAt(r, c) === initialKey) return [r, c];
    return [0, 0];
  })();
  const [pos, setPos] = useState<[number, number]>([start[0], start[1]]);
  const refs = useRef<(HTMLButtonElement | null)[]>([]);

  const move = (r: number, c: number) => {
    const nr = Math.max(0, Math.min(N - 1, r));
    const nc = Math.max(0, Math.min(N - 1, c));
    setPos([nr, nc]);
    refs.current[nr * N + nc]?.focus();
  };

  const onKey = (e: KeyboardEvent) => {
    const [r, c] = pos;
    const keys: Record<string, [number, number]> = {
      ArrowUp: [r - 1, c], ArrowDown: [r + 1, c], ArrowLeft: [r, c - 1], ArrowRight: [r, c + 1],
      Home: [r, 0], End: [r, N - 1],
    };
    const next = keys[e.key];
    if (next) {
      e.preventDefault();
      move(next[0], next[1]);
    }
  };

  const selected = classAt(pos[0], pos[1]);
  const top = Object.entries(weights)
    .filter(([, w]) => w >= RANGE_EMPTY_BELOW)
    .sort((a, b) => b[1] - a[1]);
  const full = top.filter(([, w]) => w === Math.max(...top.map(([, x]) => x))).map(([k]) => k);

  return (
    <figure className="range">
      <div className="range-grid" role="grid" aria-label={`The bot's estimate of your hand, ${Object.keys(weights).length} starting hands`} onKeyDown={onKey}>
        {Array.from({ length: N }, (_, r) => (
          <div role="row" key={r} className="range-row">
            {Array.from({ length: N }, (_, c) => {
              const key = classAt(r, c);
              const w = weights[key] ?? 0;
              const empty = w < RANGE_EMPTY_BELOW;
              const active = r === pos[0] && c === pos[1];
              return (
                <button
                  type="button"
                  role="gridcell"
                  key={key}
                  ref={(el) => {
                    refs.current[r * N + c] = el;
                  }}
                  tabIndex={active ? 0 : -1}
                  aria-label={`${key}, ${describe(key)}: ${pct(w)} of these hands still in the range`}
                  aria-selected={active}
                  className={`range-cell${empty ? " range-cell--empty" : ""}${w > RANGE_DARK_TEXT_ABOVE ? " range-cell--dark" : ""}${active ? " range-cell--active" : ""}`}
                  style={empty ? undefined : { background: `color-mix(in srgb, var(--accent) ${(w * 100).toFixed(1)}%, var(--panel))` }}
                  onClick={() => move(r, c)}
                  onFocus={() => setPos([r, c])}
                >
                  {key}
                </button>
              );
            })}
          </div>
        ))}
      </div>
      <p className="range-readout" aria-live="polite">
        <span className="mono range-readout-key">{selected}</span> {describe(selected)}
        {selected === initialKey ? ` (${initialLabel})` : ""} ·{" "}
        <span className="mono">{pct(weights[selected] ?? 0)}</span> of these hands still in the range
      </p>
      <figcaption className="range-caption">
        Pairs on the diagonal, suited hands above it, offsuit below. A cell's shade is the share of that hand the
        bot still thinks you could hold. Use the arrow keys to move between cells.
        <span className="range-summary">
          {" "}
          Strongest weight: <span className="mono">{full.join(", ")}</span>. In total{" "}
          <span className="mono">{top.length}</span> of {Object.keys(weights).length} starting hands carry meaningful weight.
        </span>
      </figcaption>
    </figure>
  );
}
