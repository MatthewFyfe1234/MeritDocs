import { Fragment, type ReactNode } from 'react';
import { Bibliography } from '@/components/paper';
import type { PaperConfig } from '@/components/paper';
import references from '../references.json';
import {
  Checklist, Legend, withDerived, type ContextId, type DatasetChecklist, type Entries, type FactorId, type Stage,
  type Tone,
} from './checklist';

const stages: Stage[] = ['Plan', 'Forecasting & risk', 'Control'];
/** Findings given by stage, rather than as one block. */
const isStaged = (f: unknown): f is Partial<Record<Stage, ReactNode>> =>
  !!f && typeof f === 'object' && !('$$typeof' in f) && !Array.isArray(f);

export type Dataset = {
  name: string;
  /** A highlight for the source's column in the central tables: grey for the simulation. */
  tone?: Tone;
  /** File-name stem for the PDF, e.g. 'Moodle'. */
  slug: string;
  /** What the source is, its size, and why it was chosen. */
  source?: ReactNode;
  /** How far the records are a matter of record rather than report: capture, rounding, order, overlaps. */
  quality?: ReactNode;
  /** The cut, fixed before any forecast was run, and everything done to the data before modelling, to the records. */
  preparation?: ReactNode;
  /** The master built over the source: steps, jobs, arcs and their basis, the specification, what was left out; then the model's form. */
  authoring?: ReactNode;
  /** How the forecasts were tested and scored, where the source departs from or adds to the central report's: the
      folds, the forecasts compared, and the target where it can be read more than one way. */
  scoring?: ReactNode;
  /** What the checklist shows for this source, in a few paragraphs: the figures, the reasons and what is specific to
      it; by stage, each under its part of the checklist, or as one block after the whole (the older form). */
  findings?: ReactNode | Partial<Record<Stage, ReactNode>>;
  /** Long reference lists, after the bibliography, each under its own heading. */
  appendix?: ReactNode;
  checklist: DatasetChecklist;
  /** The forecasting factors tested (see factors in checklist.tsx). */
  factors?: Entries<FactorId>;
  /** The contexts forecasts were conditioned on (see contexts in checklist.tsx). */
  contexts?: Entries<ContextId>;
};

const todo = (text: string) => <p className="paper-todo">{text}</p>;

/** One source's report, in the fixed format every source follows. */
export function makeReport(d: Dataset): PaperConfig {
  return {
    title: `SPD data report: ${d.name}`,
    authors: ['Matthew Fyfe'],
    date: 'November 2026',
    numbered: true,
    citationStyle: 'numeric',
    exportFilename: `Merit-SPD-Data-${d.slug}.pdf`,
    references,
    content: (
      <>
        <h2>Introduction</h2>
        <p>
          This report sets out the evidence from {d.name} in support of the claims of the SPD paper.  Section 2 describes the data and its preparation, Section 3 the method and Section 4 the findings, by stage of dynamic scheduling.
        </p>
        <h2>The data</h2>
        <h3>Source</h3>
        {d.source ?? todo('What the source is, its size, and why it was chosen, citing the source and its maintainers as its licence or terms ask.')}
        <h3>Record quality</h3>
        {d.quality ?? todo('Captured by a tool or typed in; round numbers against chance; steps begun before one that feeds them; agents recorded at two things at once, where timed.')}
        <h3>Preparation</h3>
        {d.preparation ?? todo('The cut, fixed before any forecast was run, and everything done to the data before modelling: names matched or grouped, values cleaned or grouped, and how each row of the source becomes its records, each metric measured and attributed; which time each metric measures (work, a step’s elapsed time, waiting, time between steps), and what is assumed where the source blurs them.')}
        <h2>Method</h2>
        <h3>Authoring the master</h3>
        {d.authoring ?? todo('Steps, jobs and arcs, and the basis of each; the specification; what was left out; then the model’s form: master process, master specification, agents, selections and records.')}
        <h3>Forecasting and scoring</h3>
        {d.scoring ?? todo('How the forecasts were tested (forward in time or leave-one-out, and why), the forecasts the model is set against, the projects scored and any not forecast, and the target where it can be read more than one way; the definitions as in the central report.')}
        <h2>Findings</h2>
        <Legend />
        {isStaged(d.findings) ? stages.map(stage => (
          <Fragment key={stage}>
            <h3>{stage}</h3>
            <Checklist entries={withDerived(d)} stage={stage} />
            {(d.findings as Partial<Record<Stage, ReactNode>>)[stage]}
          </Fragment>
        )) : (
          <>
            <Checklist entries={withDerived(d)} />
            {d.findings ?? todo('What the checklist shows for this source: the forecasting from the step baseline on, the context, control, and what is specific to the source, with the figures and their reasons.')}
          </>
        )}
        <Bibliography />
        {d.appendix}
      </>
    ),
  };
}
