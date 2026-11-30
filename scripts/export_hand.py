"""Run the engine over engine/hands/<id>.json and write the web fixtures.

    python scripts/export_hand.py            # write files
    python scripts/export_hand.py --check    # exit 1 if committed files are stale (CI)

Writes:
    web/src/data/hand<id>.json           the §3.1 fixture, `bot` block computed
    web/src/data/ev_golden.json          engine EV at every slider step (0-60%)
    web/public/policies/<version>.json   the policy itself, so visitors can read it
    web/src/data/policies/<version>.json the same file, bundled so the page can name its source
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))

from handhistory.ev import breakeven_equity, ev_call  # noqa: E402
from handhistory.fixture import build_fixture, load_hand_input, validate_fixture  # noqa: E402
from handhistory.policy import POLICY_DIR, Policy  # noqa: E402

SLIDER_MIN, SLIDER_MAX = 0, 60  # BUILD.md Cycle 2: min=0 max=60 step=1


def render(obj: object) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def outputs(hand_id: str) -> dict[Path, str]:
    hand = load_hand_input(hand_id)
    policy = Policy.load(hand["policy_version"])
    fixture = build_fixture(hand, policy)
    validate_fixture(fixture)

    pot, bet = fixture["pot_before_bet"], fixture["bet"]
    golden = {
        "hand_id": hand_id,
        "breakeven_equity": breakeven_equity(pot, bet),
        "ev_call_by_percent": {str(p): ev_call(p / 100, pot, bet) for p in range(SLIDER_MIN, SLIDER_MAX + 1)},
    }
    policy_src = (POLICY_DIR / f"{policy.version}.json").read_text(encoding="utf-8")
    return {
        ROOT / "web" / "src" / "data" / f"hand{hand_id}.json": render(fixture),
        ROOT / "web" / "src" / "data" / "ev_golden.json": render(golden),
        ROOT / "web" / "public" / "policies" / f"{policy.version}.json": policy_src,
        ROOT / "web" / "src" / "data" / "policies" / f"{policy.version}.json": policy_src,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hand", default="0001")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    stale = []
    for path, text in outputs(args.hand).items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if args.check:
            if current != text:
                stale.append(path)
        elif current != text:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
            print(f"wrote {path.relative_to(ROOT)}")
    if stale:
        for p in stale:
            print(f"stale: {p.relative_to(ROOT)} — run scripts/export_hand.py", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
