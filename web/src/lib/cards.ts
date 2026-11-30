const RANK_NAMES: Record<string, string> = {
  A: "Ace", K: "King", Q: "Queen", J: "Jack", T: "Ten", "9": "Nine", "8": "Eight",
  "7": "Seven", "6": "Six", "5": "Five", "4": "Four", "3": "Three", "2": "Two",
};

const SUITS: Record<string, { glyph: string; name: string; red: boolean }> = {
  s: { glyph: "♠", name: "spades", red: false },
  c: { glyph: "♣", name: "clubs", red: false },
  h: { glyph: "♥", name: "hearts", red: true },
  d: { glyph: "♦", name: "diamonds", red: true },
};

export interface CardView {
  rank: string;
  glyph: string;
  red: boolean;
  label: string;
}

export function cardView(code: string): CardView {
  const rank = code[0];
  const suit = SUITS[code[1]];
  return {
    rank: rank === "T" ? "10" : rank,
    glyph: suit.glyph,
    red: suit.red,
    label: `${RANK_NAMES[rank]} of ${suit.name}`,
  };
}

export function cardText(code: string): string {
  const v = cardView(code);
  return v.rank + v.glyph;
}

const ORDER = "23456789TJQKA";

/** Two hole cards -> range class key, e.g. ["Qs","Qh"] -> "QQ", ["Ah","Kh"] -> "AKs". */
export function classKey(cards: string[]): string {
  const [a, b] = [...cards].sort((x, y) => ORDER.indexOf(y[0]) - ORDER.indexOf(x[0]));
  if (a[0] === b[0]) return a[0] + b[0];
  return a[0] + b[0] + (a[1] === b[1] ? "s" : "o");
}
