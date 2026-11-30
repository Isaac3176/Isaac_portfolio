// Constants fixed by the spec rather than by the hand. Kept here so no digit
// in JSX is unexplained (BUILD.md Cycle 2 exit criteria).

/** BUILD.md Cycle 2: the slider is min=0 max=60 step=1, in percent. */
export const SLIDER = { min: 0, max: 60, step: 1 } as const;

/** DESIGN.md §7: below this weight a range cell renders empty. */
export const RANGE_EMPTY_BELOW = 0.18;

/** DESIGN.md §7: above this weight a range cell switches to dark text. */
export const RANGE_DARK_TEXT_ABOVE = 0.55;

/** Grid order: rows and columns run A..2. */
export const GRID_RANKS = "AKQJT98765432";
