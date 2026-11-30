"""Build and validate the hand fixture (BUILD.md §3.1).

Input: engine/hands/<id>.json (everything except `bot`).
Output: the same object plus a `bot` block computed by the engine.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .cards import parse_cards
from .policy import Policy
from .range_ import CLASSES

HANDS_DIR = Path(__file__).resolve().parent.parent / "hands"
DECIMALS = 4

TOP_KEYS = [
    "hand_id", "policy_version", "street", "board", "hero", "effective_stack",
    "pot_before_bet", "bet", "history", "bot",
]
BOT_KEYS = ["action_probs", "bluff_frequency", "hero_range", "range_evidence"]
EVIDENCE_KEYS = ["action_index", "label", "range_retained", "note"]


def load_hand_input(hand_id: str, directory: Path = HANDS_DIR) -> dict[str, Any]:
    with open(directory / f"{hand_id}.json", encoding="utf-8") as fh:
        return json.load(fh)


def check_hand_input(hand: dict[str, Any]) -> None:
    """Arithmetic consistency of the hand itself, before any policy runs."""
    board = parse_cards(hand["board"])
    hero = parse_cards(hand["hero"])
    if len(board) != 5 or len(hero) != 2:
        raise ValueError("river hand needs 5 board cards and 2 hero cards")
    if set(board) & set(hero):
        raise ValueError("hero cards overlap the board")
    history = hand["history"]
    last = history[-1]
    if not (last["actor"] == "bot" and last["action"] == "bet" and last["amount"] == hand["bet"]):
        raise ValueError("last history action must be the bot's river bet equal to `bet`")
    pot = sum(a.get("amount", 0) for a in history[:-1])
    if pot != hand["pot_before_bet"]:
        raise ValueError(f"history sums to {pot}, but pot_before_bet is {hand['pot_before_bet']}")


def build_fixture(hand: dict[str, Any], policy: Policy) -> dict[str, Any]:
    check_hand_input(hand)
    if hand["policy_version"] != policy.version:
        raise ValueError("hand and policy versions differ")
    board = parse_cards(hand["board"])

    hero_range, evidence = policy.hero_range(board)
    for row in evidence:
        idx = row["action_index"]
        if hand["history"][idx]["actor"] != "hero":
            raise ValueError(f"evidence row points at a non-hero action: {idx}")
    river = policy.river_strategy(board)

    r = lambda x: round(x, DECIMALS)  # noqa: E731
    bot = {
        "action_probs": {a: r(p) for a, p in river["action_probs"].items()},
        "bluff_frequency": r(river["bluff_frequency"]),
        "hero_range": {k: r(hero_range.weights[k]) for k in CLASSES},
        "range_evidence": [
            {**row, "range_retained": r(row["range_retained"])}
            for row in sorted(evidence, key=lambda e: e["action_index"])
        ],
    }
    return {**{k: hand[k] for k in TOP_KEYS if k != "bot"}, "bot": bot}


def validate_fixture(fx: dict[str, Any]) -> None:
    """Raise ValueError unless `fx` matches the §3.1 contract."""

    def need(cond: bool, msg: str) -> None:
        if not cond:
            raise ValueError(msg)

    need(list(fx.keys()) == TOP_KEYS, f"top-level keys must be {TOP_KEYS}, got {list(fx)}")
    need(isinstance(fx["hand_id"], str), "hand_id must be a string")
    need(fx["street"] == "river", "street must be 'river'")
    parse_cards(fx["board"] + fx["hero"])
    need(len(fx["board"]) == 5 and len(fx["hero"]) == 2, "board 5 cards, hero 2 cards")
    for k in ("effective_stack", "pot_before_bet", "bet"):
        need(isinstance(fx[k], (int, float)) and fx[k] > 0, f"{k} must be a positive number")
    for a in fx["history"]:
        need({"street", "actor", "action"} <= set(a), "history entries need street/actor/action")
        need(a["actor"] in ("bot", "hero"), "actor must be bot or hero")

    bot = fx["bot"]
    need(list(bot.keys()) == BOT_KEYS, f"bot keys must be {BOT_KEYS}, got {list(bot)}")
    probs = bot["action_probs"]
    need(all(0 <= p <= 1 for p in probs.values()), "action_probs must be in [0,1]")
    need(abs(sum(probs.values()) - 1) < 1e-3, "action_probs must sum to 1")
    need(0 <= bot["bluff_frequency"] <= 1, "bluff_frequency must be in [0,1]")
    need(list(bot["hero_range"].keys()) == CLASSES, "hero_range must hold all 169 classes in grid order")
    need(all(0 <= w <= 1 for w in bot["hero_range"].values()), "hero_range weights must be in [0,1]")
    prev = -1
    for row in bot["range_evidence"]:
        need(list(row.keys()) == EVIDENCE_KEYS, f"evidence keys must be {EVIDENCE_KEYS}")
        idx = row["action_index"]
        need(0 <= idx < len(fx["history"]), "action_index out of range")
        need(idx > prev, "range_evidence must be ordered by action_index")
        need(0 <= row["range_retained"] <= 1, "range_retained must be in [0,1]")
        prev = idx
