"""The hands the API will accept, computed by the engine at startup.

The server never trusts the browser's numbers on their own: the bot's bluff
frequency and the cards the visitor was shown must match what the engine
computes for that hand, and the outcome is scored here, not by the client.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from handhistory.ev import ev_call
from handhistory.fixture import HANDS_DIR, build_fixture, load_hand_input
from handhistory.policy import Policy


@dataclass(frozen=True)
class KnownHand:
    hand_id: str
    policy_version: str
    hero: frozenset[str]
    bluff_frequency: float
    ev_call: float

    def outcome(self, action: str) -> str:
        """`correct` or `mistake` by the EV of calling; `breakeven` when calling is worth exactly 0."""
        if self.ev_call == 0:
            return "breakeven"
        calling_wins = self.ev_call > 0
        return "correct" if (action == "call") == calling_wins else "mistake"


def load_known_hands(directory: Path = HANDS_DIR) -> dict[str, KnownHand]:
    known: dict[str, KnownHand] = {}
    for path in sorted(directory.glob("*.json")):
        hand = load_hand_input(path.stem, directory)
        fx = build_fixture(hand, Policy.load(hand["policy_version"]))
        bluff = fx["bot"]["bluff_frequency"]
        known[fx["hand_id"]] = KnownHand(
            hand_id=fx["hand_id"],
            policy_version=fx["policy_version"],
            hero=frozenset(fx["hero"]),
            bluff_frequency=bluff,
            ev_call=ev_call(bluff, fx["pot_before_bet"], fx["bet"]),
        )
    return known
