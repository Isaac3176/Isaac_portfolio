"""EV math (§3.2), the shipped fixture (§3.1), and the policy's own claims."""

import json
from pathlib import Path

import pytest

from handhistory.cards import parse_cards
from handhistory.ev import breakeven_equity, ev_call, final_pot
from handhistory.evaluator import evaluate
from handhistory.fixture import build_fixture, load_hand_input, validate_fixture
from handhistory.policy import Policy, bucket

ROOT = Path(__file__).resolve().parents[2]
HAND = load_hand_input("0001")
POLICY = Policy.load(HAND["policy_version"])


# ---------------------------------------------------------------- EV (§3.2)

def test_breakeven_is_quarter():
    assert breakeven_equity(HAND["pot_before_bet"], HAND["bet"]) == 0.25


def test_ev_at_breakeven_is_exactly_zero():
    assert ev_call(0.25, HAND["pot_before_bet"], HAND["bet"]) == 0.0


def test_final_pot():
    assert final_pot(100, 50) == 200


def test_ev_sign_flips_exactly_once_across_slider():
    signs = [ev_call(p / 100, 100, 50) > 0 for p in range(0, 61)]
    flips = sum(1 for a, b in zip(signs, signs[1:]) if a != b)
    assert flips == 1 and signs.index(True) == 26  # >0 from 26%, 0 at 25%


def test_ev_at_31_percent():
    # 0.31 * 150 - 0.69 * 50 = 46.5 - 34.5
    assert ev_call(0.31, 100, 50) == pytest.approx(12.0, abs=1e-9)


# ---------------------------------------------------------------- fixture (§3.1)

def test_fixture_round_trip():
    fx = build_fixture(HAND, POLICY)
    validate_fixture(fx)
    # Same thing after a JSON round trip, and identical to the committed file.
    again = json.loads(json.dumps(fx))
    validate_fixture(again)
    committed = json.loads((ROOT / "web" / "src" / "data" / "hand0001.json").read_text(encoding="utf-8"))
    assert committed == again


def test_validator_rejects_missing_hero_range_keys():
    fx = build_fixture(HAND, POLICY)
    del fx["bot"]["hero_range"]["AA"]
    with pytest.raises(ValueError):
        validate_fixture(fx)


def test_validator_rejects_unordered_evidence():
    fx = build_fixture(HAND, POLICY)
    fx["bot"]["range_evidence"].reverse()
    with pytest.raises(ValueError):
        validate_fixture(fx)


def test_history_must_sum_to_pot():
    bad = json.loads(json.dumps(HAND))
    bad["pot_before_bet"] = 99
    with pytest.raises(ValueError):
        build_fixture(bad, POLICY)


def test_evidence_points_at_hero_actions():
    fx = build_fixture(HAND, POLICY)
    for row in fx["bot"]["range_evidence"]:
        assert fx["history"][row["action_index"]]["actor"] == "hero"


def test_golden_ev_file_matches_engine():
    golden = json.loads((ROOT / "web" / "src" / "data" / "ev_golden.json").read_text(encoding="utf-8"))
    for pct, value in golden["ev_call_by_percent"].items():
        assert value == ev_call(int(pct) / 100, HAND["pot_before_bet"], HAND["bet"])


# ---------------------------------------------------------------- the policy's claim

def test_hero_beats_only_bluffs():
    """§3.2 substitutes equity = bluff_frequency. That is only valid if every
    combo the bot bets either loses to the hero (a bluff) or beats the hero
    (value), with no chops. Check every live combo in the bet range."""
    board = parse_cards(HAND["board"])
    hero = parse_cards(HAND["hero"])
    river = POLICY.river_strategy(board)
    faced = river["faced_action"]
    hero_rank = evaluate(hero + board)
    rng = river["bot_range"]
    checked = 0
    for key, w in rng.weights.items():
        if w == 0:
            continue
        for combo in rng.live_combos(key):
            b = bucket(combo, board, river["scheme"])
            if river["strategy"][b].get(faced, 0) == 0:
                continue
            bot_rank = evaluate(list(combo) + board)
            assert bot_rank != hero_rank, f"chop with {combo}"
            if b == "air":
                assert bot_rank < hero_rank, f"bluff {combo} beats the hero"
            else:
                assert bot_rank > hero_rank, f"value bet {combo} loses to the hero"
            checked += 1
    assert checked > 0


def test_policy_is_marked_hand_authored():
    assert POLICY.raw["source"] == "hand-authored"
