"""Cards, ranks, suits, and parsing ("Qs" -> Card)."""

from __future__ import annotations

from dataclasses import dataclass

RANK_CHARS = "23456789TJQKA"
SUIT_CHARS = "cdhs"

# Rank values: 2..14 (ace high). Ace-low straights are handled in the evaluator.
RANK_VALUE = {ch: i + 2 for i, ch in enumerate(RANK_CHARS)}
VALUE_RANK = {v: ch for ch, v in RANK_VALUE.items()}


@dataclass(frozen=True, order=True)
class Card:
    rank: int  # 2..14
    suit: str  # one of "cdhs"

    def __post_init__(self) -> None:
        if self.rank not in VALUE_RANK:
            raise ValueError(f"invalid rank value: {self.rank!r}")
        if self.suit not in SUIT_CHARS:
            raise ValueError(f"invalid suit: {self.suit!r}")

    def __str__(self) -> str:
        return VALUE_RANK[self.rank] + self.suit

    def __repr__(self) -> str:
        return f"Card({str(self)!r})"


def parse_card(text: str) -> Card:
    """Parse two-character notation: rank in "23456789TJQKA", suit in "cdhs".

    Strict on purpose: "10s", "qs", "QS", "Q", "Qx" are all rejected.
    """
    if not isinstance(text, str) or len(text) != 2:
        raise ValueError(f"card must be two characters like 'Qs', got {text!r}")
    rank_ch, suit_ch = text[0], text[1]
    if rank_ch not in RANK_VALUE:
        raise ValueError(f"invalid rank {rank_ch!r} in {text!r}")
    if suit_ch not in SUIT_CHARS:
        raise ValueError(f"invalid suit {suit_ch!r} in {text!r}")
    return Card(RANK_VALUE[rank_ch], suit_ch)


def parse_cards(items: list[str]) -> list[Card]:
    """Parse several cards and reject duplicates."""
    cards = [parse_card(t) for t in items]
    if len(set(cards)) != len(cards):
        raise ValueError(f"duplicate card in {items!r}")
    return cards


def full_deck() -> list[Card]:
    return [Card(r, s) for r in range(2, 15) for s in SUIT_CHARS]
