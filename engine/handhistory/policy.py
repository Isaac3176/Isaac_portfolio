"""Loads the bot's policy JSON and turns it into numbers.

The policy file is the only source of judgment. It names hand categories and
frequencies; this module only does the bookkeeping: classify each combo,
apply the frequencies, and add up the results. Nothing here is tuned.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from .cards import Card
from .evaluator import HIGH_CARD, PAIR, STRAIGHT, TWO_PAIR, evaluate
from .range_ import Combo, Range

POLICY_DIR = Path(__file__).resolve().parent.parent / "policies"

# ------------------------------------------------------------ hand features


def _ranks_with_ace_low(ranks: set[int]) -> set[int]:
    return ranks | ({1} if 14 in ranks else set())


def has_straight_draw(combo: Combo, board: list[Card]) -> bool:
    """Four to a straight where at least one hole card is part of the four,
    and no straight is made yet."""
    if evaluate([*combo, *board]).category >= STRAIGHT:
        return False
    board_r = _ranks_with_ace_low({c.rank for c in board})
    hole_r = _ranks_with_ace_low({c.rank for c in combo})
    all_r = board_r | hole_r
    for low in range(1, 11):  # windows A-5 (1..5) through T-A (10..14)
        window = set(range(low, low + 5))
        if len(window & all_r) == 4 and len(window & board_r) < 4 and window & (hole_r - board_r):
            return True
    return False


def made_category(combo: Combo, board: list[Card]) -> int:
    return evaluate([*combo, *board]).category


def is_pair_or_better(combo: Combo, board: list[Card]) -> bool:
    """A better category than the board makes on its own, so the hole cards
    contribute (a pair on the board alone doesn't count)."""
    board_cat = evaluate(board).category if len(board) >= 5 else _board_category(board)
    return made_category(combo, board) > board_cat


def _board_category(board: list[Card]) -> int:
    """Category of the board alone (for 3-4 card boards: paired or not)."""
    ranks = [c.rank for c in board]
    return PAIR if len(set(ranks)) < len(ranks) else HIGH_CARD


def bucket(combo: Combo, board: list[Card], scheme: dict[str, Any]) -> str:
    """Name the policy category a combo falls into on this board.

    Schemes (declared in the policy JSON):
      "street":  strong (two pair+) | pair | draw | air
      "river":   value (pair of `value_pair_min` or better) | showdown (other pairs) | air
    """
    kind = scheme["kind"]
    rank = evaluate([*combo, *board])
    if kind == "street":
        if rank.category >= TWO_PAIR:
            return "strong"
        if is_pair_or_better(combo, board):
            return "pair"
        if has_straight_draw(combo, board):
            return "draw"
        return "air"
    if kind == "river":
        min_pair = scheme["value_pair_min"]
        if rank.category >= TWO_PAIR:
            return "value"
        if rank.category == PAIR:
            return "value" if rank.tiebreakers[0] >= min_pair else "showdown"
        return "air"
    raise ValueError(f"unknown bucket scheme {kind!r}")


# Named predicates the policy may reference for hero-range narrowing.
PREDICATES: dict[str, Callable[[Combo, list[Card]], bool]] = {
    "pair_or_straight_draw": lambda c, b: is_pair_or_better(c, b) or has_straight_draw(c, b),
    "below_two_pair": lambda c, b: made_category(c, b) < TWO_PAIR,
}


# ------------------------------------------------------------ policy


@dataclass
class Policy:
    raw: dict[str, Any]

    @property
    def version(self) -> str:
        return self.raw["version"]

    @classmethod
    def load(cls, version: str, directory: Path = POLICY_DIR) -> "Policy":
        with open(directory / f"{version}.json", encoding="utf-8") as fh:
            raw = json.load(fh)
        if raw.get("version") != version:
            raise ValueError(f"policy file version mismatch: {raw.get('version')!r} != {version!r}")
        return cls(raw)

    # ---------------- hero: what the bot thinks you have

    def hero_range(self, board: list[Card]) -> tuple[Range, list[dict[str, Any]]]:
        """Apply each hero step in order. Returns the final range and one
        evidence row per step with the fraction of range it retained."""
        spec = self.raw["hero"]
        evidence = []
        everything = Range.full(dead=board)
        current = Range.from_spec(spec["start"]["range"], dead=board)
        evidence.append(_evidence_row(spec["start"], current.retained_vs(everything)))
        for step in spec["steps"]:
            street_board = board[: _STREET_CARDS[step["street"]]]
            pred = PREDICATES[step["keep"]]
            nxt = current.narrow(lambda c, p=pred, sb=street_board: p(c, sb), step["factor_else"])
            evidence.append(_evidence_row(step, nxt.retained_vs(current)))
            current = nxt
        return current, evidence

    # ---------------- bot: its own range and river strategy

    def bot_river_range(self, board: list[Card]) -> Range:
        spec = self.raw["bot"]
        current = Range.from_spec(spec["preflop_range"], dead=board)
        for step in spec["steps"]:
            street_board = board[: _STREET_CARDS[step["street"]]]
            freqs = step["by_category"]
            scheme = {"kind": "street"}
            current = current.reweight(lambda c, f=freqs, sb=street_board: f[bucket(c, sb, scheme)])
        return current

    def river_strategy(self, board: list[Card]) -> dict[str, Any]:
        """Aggregate action probabilities and the bluff share of the bet the
        hero faces. A bluff is a bet made with an `air` combo."""
        river = self.raw["bot"]["river"]
        scheme = {"kind": "river", "value_pair_min": river["value_pair_min"]}
        strategy: dict[str, dict[str, float]] = river["strategy"]
        actions = sorted({a for s in strategy.values() for a in s})
        faced = river["faced_action"]

        rng = self.bot_river_range(board)
        mass = {a: 0.0 for a in actions}
        faced_by_bucket: dict[str, float] = {}
        total = 0.0
        for key, w in rng.weights.items():
            if w == 0:
                continue
            for combo in rng.live_combos(key):
                b = bucket(combo, board, scheme)
                for a in actions:
                    p = w * strategy[b].get(a, 0.0)
                    mass[a] += p
                    if a == faced:
                        faced_by_bucket[b] = faced_by_bucket.get(b, 0.0) + p
                total += w
        action_probs = {a: mass[a] / total for a in actions}
        faced_total = sum(faced_by_bucket.values())
        return {
            "action_probs": action_probs,
            "bluff_frequency": faced_by_bucket.get("air", 0.0) / faced_total,
            "faced_action": faced,
            "bot_range": rng,
            "scheme": scheme,
            "strategy": strategy,
        }


_STREET_CARDS = {"flop": 3, "turn": 4, "river": 5}


def _evidence_row(step: dict[str, Any], retained: float) -> dict[str, Any]:
    return {
        "action_index": step["action_index"],
        "label": step["label"],
        "range_retained": retained,
        "note": step["note"],
    }
