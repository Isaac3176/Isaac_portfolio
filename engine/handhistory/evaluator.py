"""Hand ranking for 5 to 7 cards.

`evaluate(cards)` returns a HandRank `(category, tiebreakers)`. HandRanks
compare with `<` / `==` the way poker hands do: higher category wins, then the
tiebreakers are compared left to right.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import Iterable, NamedTuple

from .cards import Card

HIGH_CARD = 0
PAIR = 1
TWO_PAIR = 2
TRIPS = 3
STRAIGHT = 4
FLUSH = 5
FULL_HOUSE = 6
QUADS = 7
STRAIGHT_FLUSH = 8

CATEGORY_NAMES = {
    HIGH_CARD: "high card",
    PAIR: "pair",
    TWO_PAIR: "two pair",
    TRIPS: "three of a kind",
    STRAIGHT: "straight",
    FLUSH: "flush",
    FULL_HOUSE: "full house",
    QUADS: "four of a kind",
    STRAIGHT_FLUSH: "straight flush",
}


class HandRank(NamedTuple):
    category: int
    tiebreakers: tuple[int, ...]

    @property
    def name(self) -> str:
        return CATEGORY_NAMES[self.category]


def _straight_high(unique_desc: list[int]) -> int | None:
    """High card of a 5-card straight given exactly 5 unique ranks, else None."""
    if len(unique_desc) != 5:
        return None
    if unique_desc[0] - unique_desc[4] == 4:
        return unique_desc[0]
    if unique_desc == [14, 5, 4, 3, 2]:  # wheel: A-2-3-4-5 plays as 5-high
        return 5
    return None


def rank_five(cards: Iterable[Card]) -> HandRank:
    cards = list(cards)
    if len(cards) != 5:
        raise ValueError("rank_five needs exactly 5 cards")
    ranks = sorted((c.rank for c in cards), reverse=True)
    is_flush = len({c.suit for c in cards}) == 1
    straight_high = _straight_high(sorted(set(ranks), reverse=True))

    # Group by count, then by rank: e.g. full house KKK22 -> [(13,3),(2,2)].
    groups = sorted(Counter(ranks).items(), key=lambda rc: (rc[1], rc[0]), reverse=True)
    shape = [count for _, count in groups]
    ordered = tuple(rank for rank, _ in groups)

    if straight_high is not None and is_flush:
        return HandRank(STRAIGHT_FLUSH, (straight_high,))
    if shape == [4, 1]:
        return HandRank(QUADS, ordered)
    if shape == [3, 2]:
        return HandRank(FULL_HOUSE, ordered)
    if is_flush:
        return HandRank(FLUSH, tuple(ranks))
    if straight_high is not None:
        return HandRank(STRAIGHT, (straight_high,))
    if shape == [3, 1, 1]:
        return HandRank(TRIPS, ordered)
    if shape == [2, 2, 1]:
        return HandRank(TWO_PAIR, ordered)
    if shape == [2, 1, 1, 1]:
        return HandRank(PAIR, ordered)
    return HandRank(HIGH_CARD, tuple(ranks))


def evaluate(cards: Iterable[Card]) -> HandRank:
    """Best 5-card hand out of 5, 6, or 7 cards."""
    cards = list(cards)
    if not 5 <= len(cards) <= 7:
        raise ValueError(f"evaluate needs 5-7 cards, got {len(cards)}")
    if len(set(cards)) != len(cards):
        raise ValueError("duplicate cards")
    return max(rank_five(combo) for combo in combinations(cards, 5))
