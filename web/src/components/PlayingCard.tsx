import { cardView } from "../lib/cards";

interface Props {
  code: string;
  size: "board" | "hole";
  highlight?: boolean;
}

export function PlayingCard({ code, size, highlight = false }: Props) {
  const v = cardView(code);
  return (
    <span
      className={`card card--${size}${v.red ? " card--red" : ""}${highlight ? " card--river" : ""}`}
      role="img"
      aria-label={v.label + (highlight ? " (the river)" : "")}
    >
      <span aria-hidden="true" className="card-rank">{v.rank}</span>
      <span aria-hidden="true" className="card-suit">{v.glyph}</span>
    </span>
  );
}
