# Hand History — concept and design

Companion to `BUILD.md`. That file says what to build and in what order.
This one says what it is, why it exists, and exactly how it should look and
read. When the two disagree about a number or a contract, `BUILD.md` wins.

---

## 1. The idea in one paragraph

Most engineering portfolios are a list of projects you read. This one is a
project you *play*. A visitor lands on a single poker river decision — call or
fold — makes a choice in about thirty seconds, and is then shown the range the
bot assigned them, which of their earlier actions produced that estimate, and
the exact point at which the bot's decision flips. A third page checks whether
the bot's confidence actually means anything, scored against every hand real
visitors have played.

## 2. Why this and not something else

- **It's defensible.** Poker is probability under hidden information. The
  engine, the policy, and the evaluation are all real engineering, not a
  wrapper around an API.
- **It answers "why did you build this?" without effort.** It connects
  probability, the solver work from AI coursework, and backend engineering.
- **It gives a visitor a reason to stay.** A recruiter who plays one hand has
  spent more time with the work than one who scrolls a project list.
- **It is honest by construction.** The bot shows its own policy and publishes
  where it is wrong. That's a stronger claim than any adjective on a résumé.

## 3. The one thing to be remembered for

> "I played a hand against Isaac's bot, and afterward it showed me exactly what
> it thought I had — and where it was still wrong."

Every design decision serves that sentence. If a feature doesn't make that
moment sharper, it doesn't ship.

## 4. Two audiences, one page

| | Poker player | Everyone else |
|---|---|---|
| Entry point | The board and the bet | "You're paying $50 to win $200" |
| What impresses | The range grid, the policy frequencies | The slider crossing zero |
| Risk | Thinks it's shallow | Bounces at `Q♠Q♥ on J♣8♦4♠2♥K♣` |

**The design rule that follows:** the arithmetic is always visible without
poker vocabulary, and the poker vocabulary is always available for those who
want it. Breakeven equity is stated as a plain sentence before any range
notation appears. The "Don't play poker?" panel is not an afterthought — it is
load-bearing, because most recruiters are in the right-hand column.

---

## 5. The three screens

### Screen 1 — The hand

A clean replayer. Identity is settled in the top bar in under a second: name,
one mono tag (`BACKEND · ML`), and four links. Then one invitation and nothing
competing with it.

The felt is the only saturated surface on the page. Board cards sit in a row
with the river card outlined in gold — the card that created the decision. Pot
and bet sizing are mono, right-aligned, large enough to read before the text.

The hand-history rail on the right is the thing poker players look at first and
non-players ignore safely. It is a plain monospace table: street, actor, action.

Two buttons, equal weight, no default. Folding must feel like a real option or
the exercise is theatre.

### Screen 2 — The decision inspector

The reason the site exists. Three regions:

1. **The range grid** — 169 cells, the standard poker layout. The visitor sees
   at a glance that the bot had a structured belief, not a guess.
2. **"What narrowed it"** — three rows, each naming one earlier action, the
   fraction of range it eliminated, and one sentence of plain English. This is
   the explanation layer; it is what turns a pretty grid into an argument.
3. **The lever** — bluff frequency as a slider, EV recomputed live, and a
   verdict panel that flips color and copy at exactly 25%.

The lever is the largest interactive element on the page. The memorable five
seconds is watching the verdict flip from green to red as you drag past the
breakeven point. Below it, the bot's actual policy frequencies, so the visitor
sees the number was real and not a toy.

### Screen 3 — Calibration

The part almost no portfolio has. A bot that says 70% should be right about 70%
of the time; this page checks that against every hand ever played here.

Stat tiles, a predicted-vs-actual chart where a dashed outline marks perfect
calibration and a solid fill marks observed frequency, and — most importantly —
a panel listing where the bot is still wrong, with a suspected cause for each.

That failure panel is the most credible thing on the site. It must be written by
hand, from real data. Generated failure modes defeat the entire purpose.

---

## 6. Visual system

### Mood

A serious analysis tool. The reference points are solver and telemetry
interfaces, not casinos and not startup landing pages. Dark, quiet, numeric.
Gold appears rarely enough that it always means "look here."

### Color

Tokens are specified in `BUILD.md` §4. How to use them:

- `--ground` is the page. `--panel` is every card and rail. `--line` is every
  border. Three surfaces, no more.
- `--felt` appears **once per page**, on the table. It is the only place a
  saturated color covers area.
- `--accent` (gold) is for: the primary button, the river card outline, the
  active range weights, the policy's chosen action, and mono section kickers.
  Nothing else. If gold appears in more than five places on a screen, remove
  some.
- `--positive` / `--negative` carry EV verdicts and calibration bars. They also
  differ in lightness, not only hue, so the verdict is readable without color.
- `--suit-red` is `#B5403A`, not red. Pure red on a dark ground vibrates and
  reads as a casino.

### Type

- **Inter** — prose, headings, buttons.
- **IBM Plex Mono** — every number, card, street label, and micro-header.
  No exceptions. A dollar figure in proportional type looks like marketing;
  in mono it looks like output.
- Micro-headers: 11px, uppercase, `letter-spacing: 0.1em`, `--text-mute`.
  These label every panel and are the main organizing device.
- Headlines: 36–40px, weight 600, `letter-spacing: -0.02em`, max ~15–22ch.
- Body: 15–16px, `line-height: 1.6`, max ~54–62ch.

### Space

- Page padding 56px desktop, 24px at phone width.
- Panel padding 24px. Gap between panels 20px. Gap between regions 40px.
- The felt gets more room than anything else: 30px padding, and it is the only
  element allowed to feel generous.

---

## 7. Component notes

**Playing card.** 46×64px board, 52×72px hole cards. `--ivory` ground, 6px
radius, mono 19–22px, weight 600. Black suits `--ink`, red suits `--suit-red`.
The river card carries `outline: 2px solid var(--accent); outline-offset: 2px`
— an outline, not a border, so it doesn't shift layout.

**Range grid.** 13 columns, `aspect-ratio: 1`, 2px gap, 2px radius. Background
interpolates `--panel` → `--accent` by weight. Weight below 0.18 renders flat
`--panel` with `--text-mute` label, which makes the shape of the range legible
from across a room. Labels 9px mono; cells above 0.55 weight flip to dark text.

**Evidence row.** Label left, delta right in mono, then a 5px bar showing range
retained, then one sentence at 12px in `--text-mute`. The bar is proportion
retained, not eliminated — so a shorter bar means a bigger narrowing, and the
delta text states which.

**Slider.** Native `<input type="range">` with `accent-color: var(--accent)`.
Full width, 28px tall for touch. The current value is displayed at 32px mono in
gold, centered between the min and max labels — it is the number being
manipulated and should be the loudest thing in the panel.

**Verdict panel.** Border, background, and text color all swap on the sign of
EV. Kicker in 11px mono uppercase, EV in 26px mono, one sentence of plain
explanation. The copy changes too, not just the color.

**Policy bars.** Label (86px), bar, percentage (44px, right-aligned mono). The
chosen action is `--accent`; alternatives are `--text-mute` blue-grey. The
visitor should be able to tell what the bot picked without reading.

**Calibration chart.** Dashed outline = the perfectly-calibrated height.
Solid `--positive` fill = observed. Bar labels above in mono. A bucket with
fewer than 20 samples renders the words "insufficient data" instead of a bar —
never a short bar, which would read as a finding.

---

## 8. Voice

- Second person, present tense. "You called $50 to win a $200 pot."
- State the arithmetic before the jargon. Always.
- No exclamation marks. No "Welcome to my portfolio." No adjectives about the
  engineering — "robust," "powerful," "cutting-edge" are banned.
- Explanations are one sentence. If it takes two, the design is unclear.
- The bot speaks about its own reasoning plainly: "The bot reads a checked turn
  as mostly not-a-king, which is why it bluffed the river."
- Where the bot is wrong, say so flatly and give the suspected cause. No
  hedging, no spin.

**Copy that must appear verbatim somewhere:**

- Hero: "You're facing a bet. Call or fold?"
- Invitation: "Play the river against my bot · 30 seconds"
- Inspector headline: "What the bot thought you had"
- Calibration headline: "A bot that says 70% should be right about 70% of the
  time"
- Privacy line: "Hands are logged anonymously — board, actions and the bot's
  own estimate. No accounts, nothing about you."

---

## 9. Accessibility

- Real `<button>`, `<a href>`, `<input>` + `<label>`. Never a clickable div.
- Contrast ≥ 4.5:1 for body text, ≥ 3:1 for 11px labels against their own
  background — check `--text-mute` on `--panel` specifically, it is the
  closest call in the palette.
- The range grid is information, not decoration: give it a caption and make
  cells focusable, or provide a text summary of the top-weighted hands.
- The verdict never relies on color alone — the kicker text says
  "CALLING IS PROFITABLE" / "CALLING LOSES MONEY".
- Respect `prefers-reduced-motion`. There is almost no motion by design.
- Everything works at 390px wide. The range grid may scale, never clip.

---

## 10. What this site is not

- Not a casino. No chips, no felt texture, no card-flip animations, no sound.
- Not a poker trainer. One hand, one decision. Scope creep toward "practice
  mode" kills it.
- Not a résumé replacement. The résumé is one click away in the top bar and
  always visible. This site earns attention; the résumé carries the detail.
- Not a black box. If a number appears, the visitor can find out where it came
  from.
- Not finished when it's pretty. It's finished when the calibration page has
  real data in it.

---

## 11. Open questions for Isaac

Answer these before Cycle 2; they change what gets built.

1. Does the AI-coursework solver output a usable policy for this node, or is
   `river_v1.json` hand-authored from equilibrium approximations? Either is
   fine — but the site must say which, and the résumé bullet depends on it.
2. One hand forever, or a small rotation of three to five? One is tighter and
   makes the shareable replay trivial. A rotation makes the calibration page
   more interesting sooner.
3. Does the top bar link a PDF résumé, or a résumé page on the same site?
