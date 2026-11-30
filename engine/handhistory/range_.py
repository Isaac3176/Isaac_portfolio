"""169-class starting-hand ranges with weights.

A class key is "AA" (pair), "AKs" (suited) or "AKo" (offsuit), higher rank
first. A class weight w in [0, 1] means: of this class's live combos, a
fraction w is still believed to be in the range.

Grid order (`CLASSES`) is the standard 13x13 layout: rows and columns run
A..2, pairs on the diagonal, suited above it, offsuit below it.
"""

from __future__ import annotations

from itertools import combinations
from typing import Callable, Iterable, Mapping

from .cards import RANK_CHARS, RANK_VALUE, SUIT_CHARS, Card

GRID_RANKS = RANK_CHARS[::-1]  # "AKQJT98765432"

Combo = tuple[Card, Card]


def _grid_classes() -> list[str]:
    out = []
    for i, hi in enumerate(GRID_RANKS):
        for j, lo in enumerate(GRID_RANKS):
            if i == j:
                out.append(hi + hi)
            elif i < j:
                out.append(hi + lo + "s")
            else:
                out.append(lo + hi + "o")
    return out


CLASSES: list[str] = _grid_classes()
assert len(CLASSES) == 169 and len(set(CLASSES)) == 169


def class_combos(key: str) -> list[Combo]:
    """All 1326-deck combos for a class (6 pair, 4 suited, 12 offsuit)."""
    r1, r2 = RANK_VALUE[key[0]], RANK_VALUE[key[1]]
    if len(key) == 2:
        cards = [Card(r1, s) for s in SUIT_CHARS]
        return [tuple(c) for c in combinations(cards, 2)]  # type: ignore[misc]
    if key[2] == "s":
        return [(Card(r1, s), Card(r2, s)) for s in SUIT_CHARS]
    return [(Card(r1, a), Card(r2, b)) for a in SUIT_CHARS for b in SUIT_CHARS if a != b]


def class_of(combo: Combo) -> str:
    a, b = sorted(combo, key=lambda c: c.rank, reverse=True)
    hi, lo = RANK_CHARS[a.rank - 2], RANK_CHARS[b.rank - 2]
    if a.rank == b.rank:
        return hi + lo
    return hi + lo + ("s" if a.suit == b.suit else "o")


# ---------------------------------------------------------------- notation

def _rank_span(lo: str, hi: str) -> list[str]:
    a, b = RANK_VALUE[lo], RANK_VALUE[hi]
    if a > b:
        a, b = b, a
    return [RANK_CHARS[v - 2] for v in range(a, b + 1)]


def expand(token: str) -> list[str]:
    """Expand range notation into class keys.

    Supports: "AA", "AKs", "AKo", "AK" (both), "QQ+", "22-JJ", "ATs+", "KTo+",
    "A2s-A5s", "K9o-KJo".
    """
    t = token.strip()
    if "-" in t:
        left, right = t.split("-")
        if len(left) == 2 and left[0] == left[1]:  # pairs: 22-JJ
            return [r + r for r in _rank_span(left[0], right[0])]
        if left[0] != right[0] or left[2:] != right[2:]:
            raise ValueError(f"bad range span {token!r}")
        hi, suf = left[0], left[2:]
        return [hi + k + suf for k in reversed(_rank_span(left[1], right[1]))]
    if t.endswith("+"):
        base = t[:-1]
        if len(base) == 2 and base[0] == base[1]:  # QQ+
            return [r + r for r in _rank_span(base[0], "A")]
        hi, kick, suf = base[0], base[1], base[2:]
        top = RANK_CHARS[RANK_VALUE[hi] - 3]  # one below the high card
        return [hi + k + suf for k in reversed(_rank_span(kick, top))]
    if len(t) == 2 and t[0] != t[1]:
        return [t + "s", t + "o"]
    if t not in CLASSES:
        raise ValueError(f"unknown hand class {token!r}")
    return [t]


def parse_range(spec: Mapping[str, float]) -> dict[str, float]:
    """{"QQ+": 0.5, "22-JJ": 1.0, ...} -> full 169-key weight dict."""
    weights = {k: 0.0 for k in CLASSES}
    for token, w in spec.items():
        if not 0.0 <= w <= 1.0:
            raise ValueError(f"weight for {token!r} out of [0,1]: {w}")
        for key in expand(token):
            if key not in weights:
                raise ValueError(f"{token!r} expanded to unknown class {key!r}")
            weights[key] = float(w)
    return weights


# ---------------------------------------------------------------- range

class Range:
    """Immutable weighted range. `dead` cards (the board) remove combos."""

    def __init__(self, weights: Mapping[str, float], dead: Iterable[Card] = ()):
        self.weights = {k: float(weights.get(k, 0.0)) for k in CLASSES}
        self.dead = frozenset(dead)

    @classmethod
    def full(cls, dead: Iterable[Card] = ()) -> "Range":
        return cls({k: 1.0 for k in CLASSES}, dead)

    @classmethod
    def from_spec(cls, spec: Mapping[str, float], dead: Iterable[Card] = ()) -> "Range":
        return cls(parse_range(spec), dead)

    def live_combos(self, key: str) -> list[Combo]:
        return [c for c in class_combos(key) if c[0] not in self.dead and c[1] not in self.dead]

    def combo_count(self) -> float:
        """Weighted number of live combos in the range."""
        return sum(w * len(self.live_combos(k)) for k, w in self.weights.items() if w > 0)

    def reweight(self, multiplier: Callable[[Combo], float]) -> "Range":
        """Scale each class by the mean multiplier over its live combos."""
        out = {}
        for key, w in self.weights.items():
            live = self.live_combos(key)
            if w == 0 or not live:
                out[key] = 0.0
                continue
            out[key] = w * sum(multiplier(c) for c in live) / len(live)
        return Range(out, self.dead)

    def narrow(self, predicate: Callable[[Combo], bool], factor: float) -> "Range":
        """Keep combos matching `predicate`; scale the rest by `factor`."""
        if not 0.0 <= factor <= 1.0:
            raise ValueError("factor must be in [0, 1]")
        return self.reweight(lambda c: 1.0 if predicate(c) else factor)

    def retained_vs(self, before: "Range") -> float:
        """Fraction of `before`'s weighted combos still in this range."""
        prior = before.combo_count()
        return self.combo_count() / prior if prior else 0.0
