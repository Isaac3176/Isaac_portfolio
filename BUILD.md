# Hand History — build spec

A portfolio site where a visitor plays one poker river decision against a bot,
then sees exactly what the bot thought they had and why it acted.

Owner: Isaac Mulugeta · Target: live before Summer 2027 recruiting
Agent: follow cycles in order. Do not start a cycle until the previous one's
exit criteria all pass.

---

## 0. Rules for the agent

Read this section before every cycle. It overrides anything below.

1. **Never invent a number.** Every figure rendered to the page comes from a
   computation, a logged row, or a committed fixture. If a value is not yet
   measurable, render the literal placeholder `[N]` / `[0.00]` and leave it.
   This site's entire argument is that its numbers are real. One fabricated
   stat destroys it.
2. **The bot policy is data, not vibes.** It lives in a versioned JSON file and
   is readable by the visitor. No hidden heuristics in the UI layer.
3. **No auth, no accounts, no PII.** Logged hands contain board, actions,
   timings, and the bot's own estimates. Nothing identifying.
4. **Ship at the end of every cycle.** A cycle that isn't deployed isn't done.
5. **Do not start the next cycle's work early.** Especially: no database before
   Cycle 3. A fixed single hand needs no server.
6. **Ask before**: adding a dependency not listed here, changing the EV math,
   changing the public JSON contracts, or deploying to a new host.
7. **Tests before UI polish.** The engine and the EV math are the parts that
   must be correct; the rest is presentation.

---

## 1. Stack

Fixed. Do not substitute.

| Layer | Choice | Why |
|---|---|---|
| Engine | Python 3.12, no framework | Pure logic, testable, reusable |
| Engine tests | pytest | |
| Frontend | React 18 + TypeScript + Vite | |
| Styling | Plain CSS with custom properties | No Tailwind — the design is small and specific |
| Charts | Hand-rolled SVG | Two charts; a library is not worth the weight |
| API (Cycle 3+) | FastAPI | |
| DB (Cycle 3+) | PostgreSQL via SQLAlchemy + Alembic | |
| Host | Vercel (web) + Fly.io or Railway (API) | |
| CI | GitHub Actions | |

---

## 2. Repo layout

```
hand-history/
  engine/                  # Cycle 1 — pure Python, zero web deps
    handhistory/
      cards.py             # Card, Rank, Suit, parsing ("Qs" -> Card)
      evaluator.py         # 7-card hand ranking
      range_.py            # 169-combo range with weights
      policy.py            # loads policy JSON, returns action probs
      ev.py                # pot-odds and EV math
    policies/
      river_v1.json        # the bot's policy for the shipped node
    hands/
      0001.json            # the shipped hand fixture
    tests/
  web/                     # Cycle 1 — Vite app
    src/
      design/tokens.css
      components/
      routes/
      data/hand0001.json   # generated from engine, committed
  api/                     # Cycle 3 — FastAPI
  scripts/
    export_hand.py         # engine fixture -> web/src/data
    calibration.py         # Cycle 4 — logged hands -> calibration.json
  BUILD.md
  README.md
```

---

## 3. Core contracts

Freeze these in Cycle 1. Changing them later means re-exporting fixtures.

### 3.1 Hand fixture (`engine/hands/0001.json`)

```json
{
  "hand_id": "0001",
  "policy_version": "river_v1",
  "street": "river",
  "board": ["Jc", "8d", "4s", "2h", "Kc"],
  "hero": ["Qs", "Qh"],
  "effective_stack": 280,
  "pot_before_bet": 100,
  "bet": 50,
  "history": [
    { "street": "preflop", "actor": "bot", "action": "raise", "amount": 6 },
    { "street": "preflop", "actor": "hero", "action": "call", "amount": 6 },
    { "street": "flop", "actor": "bot", "action": "bet", "amount": 8 },
    { "street": "flop", "actor": "hero", "action": "call", "amount": 8 },
    { "street": "turn", "actor": "bot", "action": "check" },
    { "street": "turn", "actor": "hero", "action": "check" },
    { "street": "river", "actor": "bot", "action": "bet", "amount": 50 }
  ],
  "bot": {
    "action_probs": { "bet_50": 0.68, "check": 0.29, "bet_120": 0.03 },
    "bluff_frequency": 0.31,
    "hero_range": { "AA": 0.05, "AKs": 0.42, "QQ": 0.88 },
    "range_evidence": [
      {
        "action_index": 3,
        "label": "You called the flop bet",
        "range_retained": 0.59,
        "note": "Folded out the hands with nothing. Kept pairs and draws."
      }
    ]
  }
}
```

`hero_range` holds all 169 keys, weight 0.0–1.0. `range_evidence` entries index
into `history`. Every number in `bot` is produced by `engine`, never typed by hand.

### 3.2 EV math (`engine/ev.py`) — exact, do not improvise

```
call_amount      = bet
final_pot        = pot_before_bet + bet + call_amount
breakeven_equity = call_amount / final_pot
ev_call          = equity * (pot_before_bet + bet) - (1 - equity) * call_amount
```

For the shipped hand: breakeven = 50/200 = **0.25**, and
`ev_call(0.25) == 0.0` exactly. Assert this in a test.

When the hero beats only bluffs, `equity == bluff_frequency`. The site's slider
drives that substitution and nothing else.

---

## 4. Design tokens (`web/src/design/tokens.css`)

Serious analysis tool, not a casino. Copy these literally.

```css
:root {
  --ground:      #0E1621;   /* page */
  --panel:       #131F2B;   /* cards, rails */
  --line:        #22303F;   /* borders */
  --felt:        #14382F;   /* table only */
  --felt-line:   #1F5546;
  --ivory:       #F4F1E8;   /* playing cards */
  --ink:         #1A1A18;   /* black suits */
  --suit-red:    #B5403A;   /* muted, never #FF0000 */
  --text:        #E8E6DF;
  --text-dim:    #A6B3C0;
  --text-mute:   #76848F;
  --accent:      #D9A441;   /* gold — actions, highlights */
  --positive:    #5FA98C;   /* +EV, calibration bars */
  --negative:    #E8A9A2;
}
```

- Type: **Inter** for prose, **IBM Plex Mono** for every number, card, and label.
  No number anywhere in proportional type.
- Uppercase mono micro-labels at 11px / `letter-spacing: 0.1em` for panel headers.
- Touch targets ≥ 44px. Body text ≥ 4.5:1 contrast — verify, don't assume.
- No gradients, no glow, no emoji, no card-suit clipart.

---

## Cycle 0 — Skeleton on the internet (half a day)

Prove the pipeline before writing anything interesting.

**Build**
- Repo, Vite + React + TS app, `tokens.css`, a page with the header and name.
- GitHub Actions: typecheck + build on every PR.
- Deploy to Vercel on merge to `main`.

**Exit criteria**
- [ ] Public URL loads the header.
- [ ] A PR runs CI and blocks on failure.
- [ ] README states what the site will be, in two sentences.

---

## Cycle 1 — The hand, playable, no backend (1 weekend)

The whole v1. A visitor can play one river decision and see the result.

**Build — engine**
- `cards.py`: parse `"Qs"`, `"Jc"`. Full 52-card deck. Reject malformed input.
- `evaluator.py`: rank any 7 cards. Return `(category, tiebreakers)` comparable
  with `<`. Categories: high card → straight flush.
- `range_.py`: 169-key range, weights 0–1, `.narrow(predicate, factor)`.
- `policy.py`: load `river_v1.json`, return action probabilities for the node.
- `ev.py`: the four formulas in §3.2.
- `scripts/export_hand.py`: run the engine over `hands/0001.json` inputs and
  write the complete fixture (including `bot`) to `web/src/data/hand0001.json`.

**Build — web**
- Route `/`: header, hand-history rail, felt with board + hole cards, pot,
  Call / Fold buttons, a "Don't play poker?" explainer panel.
- Route `/h/0001?a=call` — the visitor's choice is in the URL. That *is* the
  shareable replay. No server needed.
- Result state: who won, how much.

**Tests (required to pass)**
- [ ] Evaluator: ≥ 40 cases covering every category and the ties that matter
      (same pair different kicker, board-plays-the-hand, wheel straight A-5).
- [ ] `ev_call(0.25) == 0.0` for the shipped hand.
- [ ] `breakeven_equity == 0.25`.
- [ ] Fixture round-trip: `export_hand.py` output validates against §3.1.

**Exit criteria**
- [ ] A stranger can play the hand on a phone and understand the outcome
      without knowing poker.
- [ ] `/h/0001?a=call` reproduces the same screen on another device.
- [ ] Lighthouse accessibility ≥ 95.
- [ ] Deployed.

**Non-goals**: database, multiple hands, animations, sound.

---

## Cycle 2 — The decision inspector (3–4 days)

The reason the site exists. Everything here reads from the fixture.

**Build**
- **Range grid**: 13×13, standard poker layout (pairs on the diagonal, suited
  upper-right, offsuit lower-left). Cell background interpolates `--panel` →
  `--accent` by weight. Weight < 0.18 renders as empty. Labels in 9px mono.
- **Evidence rail**: one row per `range_evidence` entry — label, range retained
  as a bar, and the one-line note. Ordered by `action_index`.
- **The slider**: `min=0 max=60 step=1`, bound to bluff frequency. Live EV
  readout recomputed with §3.2 on every change. The verdict panel flips color
  and copy at the 25% breakeven point.
- **Policy panel**: the bot's real `action_probs` as labelled bars, plus its
  actual `bluff_frequency`, with a line naming the policy version.

**Exit criteria**
- [ ] Dragging the slider across 25% flips the verdict exactly once.
- [ ] EV readout at 31% equals the engine's value for 31% (assert in a test).
- [ ] Range grid renders all 169 cells and is keyboard-reachable.
- [ ] Every number on the page traces to a fixture field. Grep for hardcoded
      digits in JSX and remove them.
- [ ] Deployed.

---

## Cycle 3 — Logging (2–3 days)

Only now is a backend justified: we need data we don't have.

**Build**
- FastAPI, one route: `POST /hands` — accepts
  `{hand_id, action, decision_ms, bot_bluff_frequency, hero_shown}`.
- PostgreSQL table `played_hands` + Alembic migration. Columns: id, hand_id,
  visitor action, decision_ms, bot's estimate, outcome, created_at.
  No IP, no user agent, no identifiers.
- Rate limit by IP hash, in memory. Drop hands with `decision_ms < 2000`
  (click-through noise) — record them flagged rather than discarding silently.
- Web: fire-and-forget POST after the visitor's choice. The page never blocks
  or errors visibly if the API is down.

**Exit criteria**
- [ ] API deployed, health check green.
- [ ] Playing a hand inserts exactly one row.
- [ ] Killing the API leaves the site fully playable.
- [ ] Privacy note on the site states what's stored, matching the schema.
- [ ] Migration runs clean on an empty database.

---

## Cycle 4 — Calibration (3–4 days, gated on traffic)

**Do not start until `played_hands` holds ≥ 200 rows.** Below that the
buckets are noise and the page would be dishonest.

**Build**
- `scripts/calibration.py`: bucket the bot's predicted frequencies
  (0–20, 20–40, 40–60, 60–80, 80–90, 90+), compute observed frequency per
  bucket, Brier score, and mean drift. Write `calibration.json`. Run nightly.
- Route `/calibration`: stat tiles (hands, Brier, mean drift, p50 policy
  latency), the predicted-vs-actual bar chart (dashed outline = perfect
  calibration, solid fill = observed), and a "where it's still wrong" panel.
- The failure panel is **written by Isaac**, not generated. One sentence per
  spot naming the suspected cause.

**Exit criteria**
- [ ] Every tile shows a computed value or the literal `[N]` placeholder.
- [ ] Buckets with n < 20 render as "insufficient data", not as a bar.
- [ ] The nightly job is idempotent.
- [ ] The README explains the Brier score in one sentence for non-ML readers.

---

## Cycle 5 — Finish (2 days)

- [ ] Mobile: every screen works at 390px. Range grid scrolls or scales, never
      clips.
- [ ] `prefers-reduced-motion` respected.
- [ ] Open Graph image = the felt with the board.
- [ ] README: what it is, how to run the engine, how the policy works, how to
      read the calibration page.
- [ ] Résumé bullets written from what actually shipped — numbers from the
      repo and the database, not from this spec.

---

## Definition of done for the whole project

A recruiter who has never played poker can, in two minutes: play a hand,
understand why calling was correct, and see evidence that the bot's confidence
means something. Every number they see is one Isaac can explain the origin of.
