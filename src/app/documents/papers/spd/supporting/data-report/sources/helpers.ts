import type { ModeId } from '../checklist';
import type { Dataset } from '../dataset';

/** A source's report: its dataset in the fixed format, its key in App.tsx's documents record, and how its model is
 *  got (checklist.tsx modes), read from its importer. */
export type Source = Dataset & { doc: string; modes?: ModeId[] };

export const none = (note: string) => ({ status: 'not testable' as const, note });

/** The self-selection rows, not testable where the source's work is assigned. */
export const assigned = (note: string) => ({
  'selfselect-choice': none(note), 'selfselect-outcome': none(note), 'selfselect-bias': none(note),
});

/** The Authoring and Derivation rows, which hold for every source built. */
export const built = (projects: string, steps: number) => ({
  build: {
    status: 'tested' as const,
    note: `${projects} projects and ${steps} steps, authored without changing the model; the steps are the units the source records, not steps broken down as the model intends.`,
  },
  derivation: {
    status: 'tested' as const,
    note: 'Each project’s selection derives the steps recorded for it, the specification being built from the records.',
  },
});
