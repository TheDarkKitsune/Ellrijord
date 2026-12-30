import type { ExpressionName } from '../data/characters';

export type SpeakerId = 'tsuki' | 'hana' | 'sibling' | 'narration';

export const SPEAKERS: Record<SpeakerId, { name: string; color: string; emblem: string }> = {
  tsuki: { name: 'Tsuki', color: '#d0587a', emblem: 'fox' },
  hana: { name: 'Hana', color: '#8a5aa8', emblem: 'blossom' },
  sibling: { name: 'Sibling', color: '#3f7fb0', emblem: 'star' },
  narration: { name: '', color: '#7a6a62', emblem: '' },
};

/**
 * Effects are small and explicit: set a flag, or fire a named game action handled by the
 * DayDirector (e.g. `openCooking`). Unknown actions are rejected by the validator.
 */
export type Effect = { flag: string } | { action: DialogueAction };

export type DialogueAction =
  | 'openCooking' | 'activatePlushQuest' | 'eveningInvited' | 'goldenDone' | 'familyDone' | 'sleep'
  | 'activateBreakfast' | 'hintPlush' | 'mealDone';

export const DIALOGUE_ACTIONS: DialogueAction[] = ['openCooking', 'activatePlushQuest', 'eveningInvited', 'goldenDone', 'familyDone', 'sleep', 'activateBreakfast', 'hintPlush', 'mealDone'];

export interface Choice {
  text: string;
  next: string | null;
  effects?: Effect[];
  /** Condition key evaluated by the host; hidden when false. */
  if?: string;
}

export interface DialogueNode {
  id: string;
  speaker?: SpeakerId;
  line?: string;
  expression?: ExpressionName;
  /** Optional subtle gesture hint (ears perk, nod). */
  gesture?: 'perk' | 'nod';
  choices?: Choice[];
  /** Conditional jump node: first branch whose condition holds (or with no condition). */
  branches?: { if?: string; next: string | null }[];
  effects?: Effect[];
  next?: string | null;
}

export interface DialogueGraph {
  id: string;
  start: string;
  /** Mandatory scenes cannot be dismissed with Escape (they are short). */
  mandatory?: boolean;
  nodes: DialogueNode[];
}
