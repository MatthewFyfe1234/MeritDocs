import { Fragment, type ReactNode } from 'react';
import { Bibliography } from '@/components/paper';
import type { PaperConfig } from '@/components/paper';
import references from '../../references.json';
import {
  Checklist, Legend, withDerived, type ContextId, type DatasetChecklist, type Entries, type FactorId, type Stage,
  type Tone,
} from './checklist';

const stages: Stage[] = ['Plan', 'Forecasting & risk', 'Control'];
/** Findings given by stage, rather than as one block. */
const isStaged = (f: unknown): f is Partial<Record<Stage, ReactNode>> =>
  !!f && typeof f === 'object' && !('$$typeof' in f) && !Array.isArray(f);

/** What the sources do not record that the model would use, coded for the source reports to cite, in the order of
    how much each limits the tests. */
export const GAPS = {
  G1: ['Descriptors', 'Several sources record attributes that serve as descriptors, but in none are they comprehensive, and most describe the whole project, at the root, so every step reads the same values. Below the root, only DSLIB’s planned values and the machine shop’s part features sit on the nodes whose steps they bear on.'],
  G2: ['Steps', 'Most sources time the work at one step per job, so none gives a job broken into steps as the paper’s conventions set out.'],
  G3: ['Products', 'Few sources record the products steps pass on, so most arcs are inferred from the order in which steps occur, or reasoned.'],
  G4: ['Exposure', 'In nearly all sources an agent’s count of executions starts with the data rather than with their first work, and no source records a criterion in force.'],
  G5: ['Timing', 'Some sources date the work only by day or week, so neither the order of steps begun close together nor contexts such as the hour can be read.'],
  G6: ['Telemetry', 'Some records are made by machine (the tablet press’s count, the bedside monitors’ vitals in intensive care), but in no source comprehensively: agents, tools and materials are not recorded by tag or sensor as they are used.'],
  G7: ['Extension', 'Selections deepen during execution, but what drove each extension goes unrecorded.'],
  G8: ['Self-selection', 'Agents self-select in some sources (the mapping’s volunteers, Moodle’s Developers), but none records a choice made against a contract’s forecasts.'],
} as const;
export type GapId = keyof typeof GAPS;

/** How the tests were run limits what they show, coded for the source reports to cite, each a limit that applies
    only where a source does what it names. */
export const LIMITS = {
  L1: ['Confounding', 'Where a context travels with the work or with another context, the records cannot tell their effects apart.'],
  L2: ['Round values', 'Values bunch on round numbers, so part of the error is the recording’s, which no forecast can remove.'],} as const;
export type LimitId = keyof typeof LIMITS;

/** Authoring in its four parts, each a paragraph or more, in this order in every report. */
export type Authoring = {
  /** The master process in figures: the way it was taken (M1-M4), its steps and jobs, its arcs given and reasoned,
      and what was left out, with counts. */
  process?: ReactNode;
  /** The master specification and selections in figures: what the nodes are, what binds them as descriptors, the way
      selections were inferred (S1-S3), and the distinct selections and processes. */
  specification?: ReactNode;
  /** The judgements specific to the domain, those a reader in the field would question. */
  choices?: ReactNode;
  /** The master against the records: steps begun before one the process puts ahead of them, and why the arcs stand. */
  records?: ReactNode;
};
const isAuthoring = (a: unknown): a is Authoring => isStaged(a);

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
  /** The master built over the source, in four parts in a fixed order (see Authoring), or one block (the older form). */
  authoring?: ReactNode | Authoring;
  /** How the forecasts were tested and scored, where the source departs from or adds to the central report's: the
      folds, the forecasts compared, and the target where it can be read more than one way. */
  scoring?: ReactNode;
  /** The metric the checklist's figures are on, named above them; a row on another opens its note with it. */
  metric?: string;
  /** What the checklist shows for this source, in a few paragraphs: the figures, the reasons and what is specific to
      it; by stage, each under its part of the checklist, or as one block after the whole (the older form). */
  findings?: ReactNode | Partial<Record<Stage, ReactNode>>;
  /** About five descriptors the source does not record but the model would use, as a table: each known before the
      project starts, the node it would be bound to, and the steps it would inform. Untested. */
  wanted?: ReactNode;
  /** The gaps the source has, by their codes in the coverage report (GAPS). */
  gaps?: GapId[];
  /** The limits on the source's tests, by their codes in the coverage report (LIMITS). */
  limits?: LimitId[];
  /** Long reference lists, after the bibliography, each under its own heading. */
  appendix?: ReactNode;
  checklist: DatasetChecklist;
  /** A report drafted but its results not manually validated: kept with the unverified sources. */
  unverified?: true;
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
          This report sets out evidence from {d.name} on the claims of the SPD paper. Section 2 describes the data and its preparation, Section 3 the method and Section 4 the findings, by stage of dynamic scheduling.
        </p>
        <h2>The data</h2>
        <h3>Source</h3>
        {d.source ?? todo('What the source is, its size, and why it was chosen, citing the source and its maintainers as its licence or terms ask.')}
        <h3>Record quality</h3>
        {d.quality ?? todo('Captured by a tool or typed in; round numbers against chance; steps begun before one that feeds them; agents recorded at two things at once, where timed.')}
        <h3>What the source does not record</h3>
        {d.gaps ? (
          <p>
            The source lacks, as the coverage report codes them (its Section 2.3):{' '}
            {d.gaps.map(g => `${g}, ${GAPS[g][0]}`).join('; ')}.
          </p>
        ) : todo('The gaps the source has, by their codes in the coverage report (G1-G8).')}
        {d.wanted ?? todo('About five descriptors the source does not record but the model would use, as a table: each known before the project starts, the node it would be bound to, and the steps it would inform.')}
        <h3>Preparation</h3>
        {d.preparation ?? todo('The cut, fixed before any forecast was run, and everything done to the data before modelling: names matched or grouped, values cleaned or grouped, and how each row of the source becomes its records, each metric measured and attributed; which time each metric measures (work, a step’s elapsed time, waiting, time between steps), and what is assumed where the source blurs them.')}
        <h2>Method</h2>
        <h3>Authoring the master</h3>
        {isAuthoring(d.authoring) ? (
          <>
            <p><strong>Note:</strong> the master process is in Appendix A.</p>
            {d.authoring.process ?? todo('The master process in figures: the way it was taken (M1-M4), its steps and jobs, its arcs given and reasoned, and what was left out, with counts.')}
            {d.authoring.specification ?? todo('The master specification and selections in figures: what the nodes are, what binds them as descriptors, the way selections were inferred (S1-S3), and the distinct selections and processes.')}
            {d.authoring.choices ?? todo('The judgements specific to the domain, those a reader in the field would question.')}
            {d.authoring.records ?? todo('The master against the records: steps begun before one the process puts ahead of them, and why the arcs stand.')}
          </>
        ) : d.authoring ?? todo('The master in four parts: the process in figures, the specification and selections in figures, the choices specific to the domain, and the master against the records.')}
        <h3>Forecasting and scoring</h3>
        {d.scoring ?? todo('How the forecasts were tested (forward in time or leave-one-out, and why), any comparison particular to the source (what the reference class forecast matches on, any other method), the projects scored and any left out, and the target where it can be read more than one way; the process baseline, plain median and scores are defined in the central report, not here.')}
        {d.limits ? (
          <p>
            The findings are limited, as the coverage report codes it (its Section 5):{' '}
            {d.limits.map(l => `${l}, ${LIMITS[l][0]}`).join('; ')}.
          </p>
        ) : todo('The limits on the tests, by their codes in the coverage report (L1-L2).')}
        <h2>Findings</h2>
        <Legend />
        {isStaged(d.findings) ? stages.map(stage => (
          <Fragment key={stage}>
            <h3>{stage}</h3>
            <Checklist entries={withDerived(d)} stage={stage} metric={d.metric} />
            {(d.findings as Partial<Record<Stage, ReactNode>>)[stage]}
          </Fragment>
        )) : (
          <>
            <Checklist entries={withDerived(d)} metric={d.metric} />
            {d.findings ?? todo('What the checklist shows for this source: the forecasting from the process baseline on, the context, control, and what is specific to the source, with the figures and their reasons.')}
          </>
        )}
        <Bibliography />
        {d.appendix}
      </>
    ),
  };
}
