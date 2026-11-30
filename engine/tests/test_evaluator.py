"""Evaluator: every category, and the ties that matter (BUILD.md Cycle 1)."""

import pytest

from handhistory.cards import parse_cards
from handhistory.evaluator import (
    FLUSH, FULL_HOUSE, HIGH_CARD, PAIR, QUADS, STRAIGHT, STRAIGHT_FLUSH, TRIPS, TWO_PAIR,
    evaluate,
)


def ev(text: str):
    return evaluate(parse_cards(text.split()))


# ---------------------------------------------------------------- categories (20)

CATEGORY_CASES = [
    ("As Kd 9c 7h 3s 2d 4c", HIGH_CARD),
    ("Ts 8d 6c 4h 2s", HIGH_CARD),
    ("As Ad 9c 7h 3s 2d 4c", PAIR),
    ("2s 2d Kc Qh 9s", PAIR),
    ("As Ad 9c 9h 3s 2d 4c", TWO_PAIR),
    ("Ks Kd 3c 3h 7s", TWO_PAIR),
    ("As Ad Ac 7h 3s 2d 4c", TRIPS),
    ("5s 5d 5c Kh Qs", TRIPS),
    ("9s Td Jc Qh Ks 2d 2c", STRAIGHT),
    ("As 2d 3c 4h 5s Kd Kc", STRAIGHT),
    ("Ts Jd Qc Kh As", STRAIGHT),
    ("6h 7h 8c 9d Ts", STRAIGHT),
    ("As Ks 9s 7s 3s 2d 4c", FLUSH),
    ("2h 4h 6h 8h Th", FLUSH),
    ("As Ad Ac 7h 7s 2d 4c", FULL_HOUSE),
    ("3s 3d 3c 2h 2s", FULL_HOUSE),
    ("As Ad Ac Ah 7s 2d 4c", QUADS),
    ("8s 8d 8c 8h 2s", QUADS),
    ("9s Ts Js Qs Ks 2d 2c", STRAIGHT_FLUSH),
    ("As 2s 3s 4s 5s", STRAIGHT_FLUSH),
]


@pytest.mark.parametrize("cards,category", CATEGORY_CASES)
def test_category(cards, category):
    assert ev(cards).category == category


# ---------------------------------------------------------------- ordering (14)

BEATS = [
    # (stronger, weaker)
    ("As Ad 2c 3h 7s", "Ks Kd Ac Qh Js"),          # higher pair wins
    ("As Ad Kc 3h 7s", "Ah Ac Qd 3s 7d"),          # same pair, better kicker
    ("As Ad Kc Qh 7s", "Ah Ac Kd Qs 6d"),          # same pair, 3rd kicker decides
    ("Ks Kd 2c 2h 7s", "Qs Qd Jc Jh As"),          # higher top pair in two pair
    ("Ks Kd 3c 3h 7s", "Kh Kc 2d 2s As"),          # same top pair, higher second pair
    ("Ks Kd 3c 3h 8s", "Kh Kc 3d 3s 7d"),          # two pair, kicker decides
    ("2s 2d 2c 4h 5s", "As Ad Kc Kh Qs"),          # trips beat two pair
    ("6s 2d 3c 4h 5s", "As 2d 3h 4c 5d"),          # 6-high straight beats the wheel
    ("As 2d 3c 4h 5s", "Ks Kd Kc 7h 2s"),          # wheel still beats trips
    ("As Ks 9s 7s 3s", "Ts Jd Qc Kh Ad"),          # flush beats straight
    ("As Ks 9s 7s 3s", "Ah Kh 9h 7h 2h"),          # flush vs flush: last card
    ("3s 3d 3c 2h 2s", "As Ks Qs 9s 2s"),          # boat beats flush
    ("Ks Kd Kc 2h 2s", "Qs Qd Qc Ah As"),          # boat: trips rank first
    ("2s 2d 2c 2h 3s", "As Ad Ac Kh Ks"),          # quads beat boat
]


@pytest.mark.parametrize("hi,lo", BEATS)
def test_ordering(hi, lo):
    assert ev(hi) > ev(lo)


# ---------------------------------------------------------------- ties (8)

TIES = [
    # Board plays: both players' hole cards are lower than the board's five.
    ("Ts Jd Qc Kh As 2c 3d", "Ts Jd Qc Kh As 4c 5h"),
    ("Ah Ad Ac Kh Ks 2c 3d", "Ah Ad Ac Kh Ks 4s 5c"),
    # Same pair, same kickers, different suits.
    ("As Ad Kc Qh 7s", "Ah Ac Kd Qs 7d"),
    # Kicker beyond the best five doesn't count.
    ("Ks Kd Qc Qh As 2c 3d", "Ks Kd Qc Qh As 4h 5h"),
    # Quads on board: highest remaining card plays, both hold lower.
    ("8s 8d 8c 8h Ks 2c 3d", "8s 8d 8c 8h Ks 4c 5h"),
    # Two different wheels.
    ("As 2d 3c 4h 5s", "Ad 2c 3h 4s 5d"),
    # Same straight, one player has a pair too.
    ("5s 6d 7c 8h 9s 9d 2c", "5s 6d 7c 8h 9s 2h 3c"),
    # Same flush high cards.
    ("As Ks 9s 7s 3s", "Ah Kh 9h 7h 3h"),
]


@pytest.mark.parametrize("a,b", TIES)
def test_ties(a, b):
    assert ev(a) == ev(b)


# ---------------------------------------------------------------- details (6)

def test_wheel_is_five_high():
    assert ev("As 2d 3c 4h 5s").tiebreakers == (5,)


def test_no_wraparound_straight():
    assert ev("Qs Kd Ac 2h 3s").category == HIGH_CARD


def test_seven_cards_picks_best_five():
    # Board has a straight; hero's hole cards make a flush.
    r = ev("9h Th Jc Qd Kh 2h 3h")
    assert r.category == FLUSH


def test_three_pairs_uses_best_two_and_best_kicker():
    r = ev("As Ad Kc Kh 7s 7d 2c")
    assert r.category == TWO_PAIR and r.tiebreakers == (14, 13, 7)


def test_two_trips_make_full_house():
    r = ev("9s 9d 9c 4h 4s 4d 2c")
    assert r.category == FULL_HOUSE and r.tiebreakers == (9, 4)


def test_rejects_bad_sizes_and_duplicates():
    with pytest.raises(ValueError):
        evaluate(parse_cards("As Kd Qc Jh".split()))
    with pytest.raises(ValueError):
        evaluate(parse_cards("As Kd Qc Jh Ts".split()) + parse_cards(["As"]))


def test_shipped_hand_qq_is_one_pair_of_queens():
    r = ev("Qs Qh Jc 8d 4s 2h Kc")
    assert r.category == PAIR and r.tiebreakers[0] == 12
