"""Pot odds and EV — exactly the four formulas in BUILD.md §3.2. Do not improvise."""

from __future__ import annotations


def call_amount(bet: float) -> float:
    return bet


def final_pot(pot_before_bet: float, bet: float) -> float:
    return pot_before_bet + bet + call_amount(bet)


def breakeven_equity(pot_before_bet: float, bet: float) -> float:
    return call_amount(bet) / final_pot(pot_before_bet, bet)


def ev_call(equity: float, pot_before_bet: float, bet: float) -> float:
    """EV of calling, in chips. Folding is 0 by definition (sunk chips excluded)."""
    if not 0.0 <= equity <= 1.0:
        raise ValueError("equity must be in [0, 1]")
    return equity * (pot_before_bet + bet) - (1 - equity) * call_amount(bet)
