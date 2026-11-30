import hand0001 from "../data/hand0001.json";

// Types for the §3.1 fixture contract.
export type Street = "preflop" | "flop" | "turn" | "river";
export type Actor = "bot" | "hero";

export interface HistoryAction {
  street: Street;
  actor: Actor;
  action: string;
  amount?: number;
}

export interface Evidence {
  action_index: number;
  label: string;
  range_retained: number;
  note: string;
}

export interface Hand {
  hand_id: string;
  policy_version: string;
  street: "river";
  board: string[];
  hero: string[];
  effective_stack: number;
  pot_before_bet: number;
  bet: number;
  history: HistoryAction[];
  bot: {
    action_probs: Record<string, number>;
    bluff_frequency: number;
    hero_range: Record<string, number>;
    range_evidence: Evidence[];
  };
}

const HANDS: Record<string, Hand> = {
  "0001": hand0001 as Hand,
};

export const DEFAULT_HAND_ID = "0001";

export function getHand(id: string): Hand | undefined {
  return HANDS[id];
}

export type Choice = "call" | "fold";

export function parseChoice(value: string | null): Choice | null {
  return value === "call" || value === "fold" ? value : null;
}
