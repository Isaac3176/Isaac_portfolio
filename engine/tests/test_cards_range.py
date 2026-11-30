import pytest

from handhistory.cards import Card, full_deck, parse_card, parse_cards
from handhistory.range_ import CLASSES, Range, class_combos, class_of, expand


@pytest.mark.parametrize("text,rank,suit", [("Qs", 12, "s"), ("Jc", 11, "c"), ("2h", 2, "h"), ("Ad", 14, "d"), ("Tc", 10, "c")])
def test_parse(text, rank, suit):
    assert parse_card(text) == Card(rank, suit)
    assert str(parse_card(text)) == text


@pytest.mark.parametrize("bad", ["10s", "qs", "QS", "Q", "Qx", "", "Qss", "1s", None])
def test_parse_rejects(bad):
    with pytest.raises(ValueError):
        parse_card(bad)


def test_duplicates_rejected():
    with pytest.raises(ValueError):
        parse_cards(["Qs", "Qs"])


def test_deck():
    deck = full_deck()
    assert len(deck) == 52 and len(set(deck)) == 52


def test_169_classes_and_1326_combos():
    assert len(CLASSES) == 169
    assert sum(len(class_combos(k)) for k in CLASSES) == 1326
    assert CLASSES[0] == "AA" and CLASSES[1] == "AKs" and CLASSES[13] == "AKo" and CLASSES[-1] == "22"


def test_class_of_roundtrip():
    for k in CLASSES:
        for combo in class_combos(k):
            assert class_of(combo) == k


@pytest.mark.parametrize("token,expected", [
    ("QQ+", ["QQ", "KK", "AA"]),
    ("22-44", ["22", "33", "44"]),
    ("ATs+", ["AKs", "AQs", "AJs", "ATs"]),
    ("KTo+", ["KQo", "KJo", "KTo"]),
    ("A2s-A4s", ["A4s", "A3s", "A2s"]),
    ("AK", ["AKs", "AKo"]),
    ("T9s", ["T9s"]),
])
def test_expand(token, expected):
    assert sorted(expand(token)) == sorted(expected)


def test_narrow_keeps_matches_and_scales_rest():
    r = Range.from_spec({"AA": 1.0, "72o": 1.0})
    out = r.narrow(lambda c: c[0].rank == 14, 0.25)
    assert out.weights["AA"] == 1.0
    assert out.weights["72o"] == 0.25


def test_dead_cards_remove_combos():
    r = Range.from_spec({"AA": 1.0}, dead=parse_cards(["As"]))
    assert r.combo_count() == 3  # 6 combos, 3 contain the ace of spades


def test_retained_fraction():
    before = Range.from_spec({"AA": 1.0, "KK": 1.0})
    after = before.narrow(lambda c: c[0].rank == 14, 0.0)
    assert after.retained_vs(before) == 0.5
