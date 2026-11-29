import type { CSSProperties, ReactNode } from 'react';

/** A highlight for a row or column: red for one still in question, grey for one set apart (the simulation). */
export type Tone = 'red' | 'grey';
export const toneStyle: Record<Tone, CSSProperties> = {
  red: { color: '#b3261e' },
  grey: { color: '#8a8a8a' },
};
const tone = (t?: Tone) => (t ? toneStyle[t] : undefined);

/** The stages of dynamic scheduling (Vanhoucke), under which the checklist's rows fall, each a heading row. */
const stages = ['Plan', 'Forecasting & risk', 'Control'] as const;
export type Stage = (typeof stages)[number];

const PLAN = 'Plan', RISK = 'Forecasting & risk', CONTROL = 'Control';
const DESCRIPTORS = 'With descriptors', CONTEXT = 'With context', MIXED = 'Mixed context',
  EXTENSION = 'Extension', PROGRESS = 'During progress', CONTRACTS = 'Contracts', ACCUMULATION = 'Accumulation';

/** The concepts and claims every source is checked against, by stage; rows sharing a group sit indented under it.
    Forecasting runs from the step baseline, with neither descriptors nor context, through each added in turn, to mixed
    contexts, each context a forecast filtered on it; a sub row sits under the row before it. tone 'red' marks a row
    still in question. */
export const checklist: readonly {
  id: string; stage: Stage; group?: string; sub?: true; name: string; claim: string; tone?: Tone;
  /** A row standing for the rest of an open-ended group, its claim shown as it is, never as a gap to fill. */
  open?: true;
}[] = [
  { id: 'build', stage: PLAN, name: 'Authoring', claim: 'The domain translates into SPD’s master objects.' },
  { id: 'derivation', stage: PLAN, name: 'Derivation', claim: 'Each project’s selection derives the steps and order its records show.' },
  { id: 'contracts', stage: PLAN, group: CONTRACTS, name: 'Generation', claim: 'Each job’s contract is generated from the process and the trace.' },
  { id: 'job-whole', stage: PLAN, group: CONTRACTS, name: 'Continuity', claim: 'A step goes faster when the agent who did the step before it carries on.' },
  { id: 'selfselect', stage: PLAN, group: CONTRACTS, name: 'Self-selection', claim: '' },
  { id: 'selfselect-choice', stage: PLAN, group: CONTRACTS, sub: true, name: 'Choice', claim: 'Agents shown a contract’s forecasts take the work they are best placed for.' },
  { id: 'selfselect-outcome', stage: PLAN, group: CONTRACTS, sub: true, name: 'Outcome', claim: 'Self-selected work goes better than assigned work.' },
  { id: 'selfselect-bias', stage: PLAN, group: CONTRACTS, sub: true, name: 'Bias in the trace', claim: 'Self-selection biases the trace towards agents’ strengths.' },
  { id: 'forecasting', stage: RISK, name: 'Step baseline', claim: 'Forecasts accumulated from each step’s past records, with no descriptors or context, are calibrated at the risk level set.' },
  { id: 'thinning', stage: RISK, name: 'Less history needed', claim: 'Forecasts built from each step’s records need fewer past projects than forecasts of the whole project.' },
  { id: 'selection', stage: RISK, name: 'Against reference class forecasting', claim: 'Forecasts built from each step’s records are more accurate than forecasts of the whole project from past projects’ totals.' },
  { id: 'metric-kind', stage: RISK, name: 'Any kind of metric', claim: 'The model forecasts any metric the trace records, numerical or categorical, a category as its distribution over the categories.' },
  { id: 'descriptors', stage: RISK, group: DESCRIPTORS, name: 'Numerical descriptors', claim: 'Metrics of a step scale with associated numerical descriptor values.' },
  { id: 'descriptors-categorical', stage: RISK, group: DESCRIPTORS, name: 'Categorical descriptors', claim: 'Metrics of a step differ with associated categorical descriptor values.' },
  { id: 'materials', stage: RISK, group: DESCRIPTORS, name: 'Materials', claim: 'A product’s state before a step forecasts the materials the step uses, and their quantity.' },
  { id: 'dependent', stage: RISK, group: DESCRIPTORS, name: 'Dependent metrics', claim: 'A metric is forecast at the quantity of another it depends on (a dose and its response).' },
  { id: 'context-agent', stage: RISK, group: CONTEXT, name: 'Agent', claim: '' },
  { id: 'context-tool', stage: RISK, group: CONTEXT, name: 'Tool', claim: '' },
  { id: 'context-material', stage: RISK, group: CONTEXT, name: 'Material', claim: '' },
  { id: 'context-hour', stage: RISK, group: CONTEXT, name: 'Time of day', claim: '' },
  { id: 'context-other', stage: RISK, group: CONTEXT, open: true, name: '…', claim: 'Weekday, deadline, client, contract, agent certification.' },
  { id: 'context-spread', stage: RISK, group: CONTEXT, name: 'A context’s own spread', claim: 'A context changes the spread of a step’s metric, and the change persists over time.' },
  { id: 'context-apart', stage: RISK, group: CONTEXT, name: 'Attribution', claim: 'The trace separates the effects of agent, tool and material.' },
  { id: 'exposure-level', stage: RISK, group: CONTEXT, name: 'Effects of exposure', claim: 'A context’s typical value and spread at a step change with its exposure, as an agent learns or a tool wears.' },
  { id: 'pooled', stage: RISK, group: MIXED, name: 'Cross-dimensional forecasts', claim: 'A step’s forecast draws on every context its records share (agent, tool, certificate, district), each weighted by what its records tell.' },
  { id: 'transfer', stage: RISK, group: MIXED, name: 'Transfer', claim: 'Steps shared across project types let a sparse type be forecast from the records of others.' },
  { id: 'cold-start', stage: RISK, group: MIXED, name: 'Given forecasts and the first records', claim: 'Where the trace is thin, a given forecast mixed with the first projects’ records beats either alone.' },
  { id: 'unimodal', stage: RISK, name: 'Unimodal spread', claim: 'Once a step’s descriptors and context are accounted for, its spread around the forecast is unimodal; a spread still multimodal marks an incomplete relationship.' },
  { id: 'along-paths', stage: RISK, group: ACCUMULATION, name: 'Along the path', claim: 'Elapsed values accumulated along the process forecast better than the steps’ sum, where steps overlap.' },
  { id: 'merge', stage: RISK, group: ACCUMULATION, name: 'At a merge', claim: 'At a step fed by several paths, the maximum taken over their distributions forecasts better than the critical path of medians.' },
  { id: 'sum-percentiles', stage: RISK, group: ACCUMULATION, name: 'A percentile of a sum', claim: 'Accumulating distributions is calibrated where summing the steps’ percentiles is too cautious.' },
  { id: 'correlated', stage: RISK, group: ACCUMULATION, name: 'Steps running together', claim: 'Where a project’s steps run long together, accumulating them as dependent is calibrated where accumulating them as independent is too narrow.' },
  { id: 'interaction', stage: RISK, group: ACCUMULATION, tone: 'red', name: 'Co-selected nodes', claim: 'Co-selected nodes interact, so the additive forecast under-predicts them.' },
  { id: 'floors', stage: RISK, name: 'Eligibility criteria', claim: 'Criteria on an agent’s recorded exposure or performance admit agents who overrun less.' },
  { id: 'extension', stage: CONTROL, group: EXTENSION, name: 'Selections deepen', claim: 'Selections deepen during execution, and earlier records stay valid.' },
  { id: 'reissue', stage: CONTROL, group: EXTENSION, name: 'Contracts re-issued', claim: 'Where extension changes a job’s steps, its contract re-offered from the grown selection is calibrated where the original runs over.' },
  { id: 'next-node', stage: CONTROL, group: EXTENSION, name: 'Likelihood of a further node', claim: 'The trace gives the likelihood of a further selection, given the current selection and its descriptors.' },
  { id: 'extension-effects', stage: CONTROL, group: EXTENSION, name: 'Effects on extension', claim: 'An agent’s findings or decisions extend the selection, adding steps downstream.' },
  { id: 'reforecast', stage: CONTROL, group: PROGRESS, name: 'Steps completed', claim: 'Forecasts of the final duration or cost (EAC), updated as steps complete, are more accurate than one for the whole project.' },
  { id: 'earned-value', stage: CONTROL, group: PROGRESS, name: 'Against earned value', claim: 'Forecasts of the final cost at each tracking period come near earned value’s, read from other projects’ records rather than the project’s own performance.' },
  { id: 'downstream', stage: CONTROL, group: PROGRESS, name: 'Earlier steps’ context', claim: 'The context of an earlier step in the project (who did it, with what) bears on a later step’s forecast.' },
  { id: 'progress-outputs', stage: CONTROL, group: PROGRESS, name: 'Outputs delivered', claim: 'The outputs delivered show which inputs a step fed by several paths still waits on, sharpening its forecast.' },
  { id: 'progress-telemetry', stage: CONTROL, group: PROGRESS, name: 'Telemetry', claim: 'Telemetry within a step reads its progress from the work itself, sharpening the forecast of what remains.' },
  { id: 'deviations', stage: CONTROL, name: 'Deviations', claim: 'Deviations are better read at the job or project level than at the step.' },
];

/** A group's claim, given once on its heading row where its rows share one. */
const groupClaims: Record<string, string> = {
  [CONTEXT]: 'Forecasts filtered on each context recorded in the trace, without the descriptors, are more accurate than the step baseline, for whichever metric the source forecasts.',
};

/** The checklist's rows under each stage, a group's name given before its first row. */
const byStage = stages.map(stage => ({
  stage,
  rows: checklist.filter(t => t.stage === stage).map((t, i, rows) => ({
    ...t, opensGroup: t.group && t.group !== rows[i - 1]?.group ? t.group : undefined,
  })),
}));

/** A stage's heading row opens with a strong rule, a group's with a light one. */
const stageRule: CSSProperties = { borderTop: '1.5px solid #444', paddingTop: '2mm' };
const groupRule: CSSProperties = { borderTop: '0.5px solid #bbb' };
/** The status column, ruled either side so the table holds together down its length. */
const statusCol: CSSProperties = { textAlign: 'center', borderLeft: '0.5px solid #bbb', borderRight: '0.5px solid #bbb' };

/** A row's name cell, indented under its group, and further under the row before it. */
const nameCell = (t: { name: string; group?: string; sub?: true }) => (
  <td style={t.sub ? { paddingLeft: '10mm' } : t.group ? { paddingLeft: '5mm' } : undefined}>{t.name}</td>
);

export type TestId = string;

export type Status = 'tested' | 'partial' | 'not testable' | 'not yet run';

/** A row's status and note; in Forecasting & risk, also its typical error (%) and share over at r = 0.8, its change
    read against the forecast it builds on: the step baseline's, or from where it builds on another (the descriptors
    alone, for a context), unless the row is scored on another basis (base: false). */
export type ChecklistEntry = {
  status: Status; note: ReactNode; error?: number; over?: number; from?: number; base?: false;
};

/** Forecasting & risk's note cell: the figures, then the note, in fixed columns down the stage. */
const figuresGrid: CSSProperties = { display: 'grid', gridTemplateColumns: '12mm 12mm 14mm 1fr', columnGap: '2mm' };
const figure: CSSProperties = { textAlign: 'center' };
/** The checklist runs over several pages, so it breaks between rows rather than starting on a fresh page. */
const breakable: CSSProperties = { breakInside: 'auto' };

/** Typical error against the step baseline's, in points. */
const againstBase = (error?: number, base?: number) =>
  error === undefined || base === undefined ? '' : error === base ? '0' : `${error > base ? '+' : '−'}${Math.abs(error - base)}`;
export type DatasetChecklist = Partial<Record<TestId, ChecklistEntry>>;

/** The same column widths for every status table: the item, its status, and the note taking the rest. */
const columns = (
  <colgroup>
    <col style={{ width: '24%' }} />
    <col style={{ width: '6%' }} />
    <col />
  </colgroup>
);

const mark: Record<Status, string> = { tested: '●', partial: '◐', 'not testable': '✕', 'not yet run': '○' };

/** The summary status of a set of entries, those not testable left aside (one item a source cannot test does not
    make the whole untestable): tested if all the rest are tested, partial if any is tested or partial, not yet run
    otherwise, and absent where none is left. */
function summary(entries: ChecklistEntry[], note: string): ChecklistEntry | undefined {
  const rest = entries.filter(e => e.status !== 'not testable');
  if (!rest.length) return undefined;
  const status: Status = rest.every(e => e.status === 'tested') ? 'tested'
    : rest.some(e => e.status === 'tested' || e.status === 'partial') ? 'partial' : 'not yet run';
  return { status, note };
}

/** A source's checklist with its Step baseline row derived from its factor entries, and a row per context from
    its context entries, so each status is entered once, unless the source gives the row itself. */
export function withDerived(
  d: { checklist: DatasetChecklist; factors?: Entries<FactorId>; contexts?: Entries<ContextId> },
): DatasetChecklist {
  const of = <K extends string>(e?: Entries<K>) => Object.values(e ?? {}) as ChecklistEntry[];
  const forecasting = summary(of(d.factors), 'From the factors in Forecasting.');
  const byContext = Object.fromEntries(Object.entries(d.contexts ?? {}).map(([k, e]) => [`context-${k}`, e]));
  const selection = d.factors?.selection;
  return { ...(forecasting && { forecasting }), ...(selection && { selection }), ...byContext, ...d.checklist };
}

/** One dataset's checklist: a row per test, with its status and a one-line note (the result, or why not). Given a
    stage, only that stage's rows, its heading left to the text around the table. */
export function Checklist({ entries, stage: only }: { entries: DatasetChecklist; stage?: Stage }) {
  const base = entries.forecasting?.error;
  /** What a group's changes are read against: the forecast its rows build on, as the first scored row gives it. */
  const groupFrom = (rows: readonly { id: string; group?: string }[], group: string) => {
    const e = rows.filter(r => r.group === group).map(r => entries[r.id])
      .find(x => x?.error !== undefined && x.base !== false);
    const from = e?.from ?? base;
    return from === undefined || !e ? undefined : `against ${from}%`;
  };
  const note = (t: (typeof checklist)[number], e?: ChecklistEntry) => {
    const text = e?.note ?? (t.open ? t.claim : <span className="paper-todo">{t.claim}</span>);
    if (t.stage !== RISK || (t.open && !e)) return text;
    const dash = e ? '–' : '';
    return (
      <div style={figuresGrid}>
        <span style={figure}>{e?.error === undefined ? dash : `${e.error}%`}</span>
        <span style={figure}>{e?.over === undefined ? dash : e.over.toFixed(2)}</span>
        <span style={figure}>
          {t.id === 'forecasting' || e?.base === false || e?.error === undefined ? dash : againstBase(e.error, e.from ?? base)}
        </span>
        <span>{text}</span>
      </div>
    );
  };
  return (
    <table style={breakable}>
      {columns}
      <thead>
        <tr>
          <th>Test</th>
          <th style={statusCol}>Status</th>
          <th>Note</th>
        </tr>
      </thead>
      <tbody>
        {byStage.filter(s => !only || s.stage === only).map(({ stage, rows }) => [
          (!only || stage === RISK) && <tr key={stage}>
            <td style={stageRule}>{!only && <strong>{stage}</strong>}</td>
            <td style={{ ...stageRule, ...statusCol }} />
            <td style={stageRule}>
              {stage === RISK && (
                <div style={{ ...figuresGrid, fontSize: '8pt', color: '#666' }}>
                  <span style={figure}>Typical error</span>
                  <span style={figure}>Over at <em>r</em> 0.8</span>
                  <span style={figure}>Change</span>
                  <span />
                </div>
              )}
            </td>
          </tr>,
          ...rows.flatMap(t => {
            const e = entries[t.id];
            return [
              t.opensGroup && (
                <tr key={t.opensGroup}>
                  <td style={groupRule}><em>{t.opensGroup}</em></td>
                  <td style={{ ...groupRule, ...statusCol }} />
                  <td style={groupRule}>
                    {t.stage === RISK ? (
                      <div style={figuresGrid}>
                        <span /><span />
                        <span style={{ ...figure, fontSize: '8pt', color: '#666' }}>
                          {groupFrom(rows, t.opensGroup) ?? ''}
                        </span>
                        <span className="paper-todo">{groupClaims[t.opensGroup] ?? ''}</span>
                      </div>
                    ) : groupClaims[t.opensGroup] && <span className="paper-todo">{groupClaims[t.opensGroup]}</span>}
                  </td>
                </tr>
              ),
              <tr key={t.id} style={tone(t.tone)}>
                {nameCell(t)}
                <td style={statusCol}>{e ? mark[e.status] : ''}</td>
                <td>{note(t, e)}</td>
              </tr>,
            ];
          }),
        ])}
      </tbody>
    </table>
  );
}

type Source = {
  name: string; tone?: Tone; checklist: DatasetChecklist; factors?: Entries<FactorId>; contexts?: Entries<ContextId>;
  /** A source's report is written, so its results verified, once its findings are. */
  findings?: unknown;
};

/** The claims across the verified sources (those whose report is written): each row's claim, marked by the best
    any shows, with the sources that test it in full and in part beneath. Given a stage, only that stage's rows,
    its heading left to the text around the table. */
export function Summary({ datasets, stage: only }: { datasets: Source[]; stage?: Stage }) {
  const named = datasets.filter(d => d.tone !== 'grey');
  const verified = named.filter(d => d.findings !== undefined);
  const across = (id: string) => {
    const by = (s: Status) => verified.filter(d => withDerived(d)[id]?.status === s).map(d => d.name);
    const tested = by('tested'), partial = by('partial');
    const status: Status | undefined = tested.length ? 'tested' : partial.length ? 'partial'
      : by('not yet run').length ? 'not yet run' : by('not testable').length ? 'not testable' : undefined;
    return { status, tested, partial };
  };
  const line = (text: string) => <div style={{ fontSize: '8.5pt', color: '#555' }}>{text}</div>;
  const sources = (label: string, names: string[]) =>
    !names.length ? null : line(names.length === verified.length
      ? `${label === 'Shown in' ? label : `${label} in`} all verified sources.`
      : `${label}: ${names.join(', ')}.`);
  return (
    <table style={breakable}>
      {columns}
      <thead>
        <tr>
          <th>Claim</th>
          <th style={statusCol}>Status</th>
          <th>Description</th>
        </tr>
      </thead>
      <tbody>
        {byStage.filter(s => !only || s.stage === only).map(({ stage, rows }) => [
          !only && (
            <tr key={stage}>
              <td style={stageRule}><strong>{stage}</strong></td>
              <td style={{ ...stageRule, ...statusCol }} />
              <td style={stageRule} />
            </tr>
          ),
          ...rows.flatMap(t => {
            const a = across(t.id);
            return [
              t.opensGroup && (
                <tr key={t.opensGroup}>
                  <td style={groupRule}><em>{t.opensGroup}</em></td>
                  <td style={{ ...groupRule, ...statusCol }} />
                  <td style={groupRule}>{groupClaims[t.opensGroup] ?? ''}</td>
                </tr>
              ),
              <tr key={t.id} style={tone(t.tone)}>
                {nameCell(t)}
                <td style={statusCol}>{a.status ? mark[a.status] : ''}</td>
                <td>
                  {t.claim}
                  {sources('Shown in', a.tested)}
                  {sources('In part', a.partial)}
                </td>
              </tr>,
            ];
          }),
        ])}
      </tbody>
    </table>
  );
}

/** The forecasting claim's factors, each switched on against its absence. */
export const factors = [
  { id: 'steps', name: 'Steps or whole', claim: 'Forecasts accumulated from steps, against one for the whole project.' },
  { id: 'selection', name: 'Selection as reference class', claim: 'Matching on the nodes selected, against case type alone.' },
] as const;

/** The contexts a forecast can be conditioned on, each against pooling over it. */
export const contexts = [
  { id: 'agent', name: 'Agent' },
  { id: 'tool', name: 'Tool' },
  { id: 'material', name: 'Material' },
  { id: 'hour', name: 'Time of day' },
  { id: 'weekday', name: 'Weekday' },
  { id: 'deadline', name: 'Deadline' },
] as const;

export type FactorId = (typeof factors)[number]['id'];
export type ContextId = (typeof contexts)[number]['id'];
export type Entries<K extends string> = Partial<Record<K, ChecklistEntry>>;

/** One source's entries for a list of items: a row per item, with its status and note (blank where not assessed). */
export function EntryTable<K extends string>({ items, entries, label }: {
  items: readonly { id: K; name: string }[];
  entries?: Entries<K>;
  label: string;
}) {
  return (
    <table>
      {columns}
      <thead>
        <tr>
          <th>{label}</th>
          <th style={statusCol}>Status</th>
          <th>Note</th>
        </tr>
      </thead>
      <tbody>
        {items.map(i => {
          const e = entries?.[i.id];
          return (
            <tr key={i.id}>
              <td>{i.name}</td>
              <td style={statusCol}>{e ? mark[e.status] : ''}</td>
              <td>{e?.note ?? ''}</td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

/** The ways a source's model is got: its process from one or more, its selections from one, and whether what is
    known before execution is bound on them. */
export const modes = [
  { id: 'workflow', name: 'Source’s workflow', group: 'Process' },
  { id: 'reasoned', name: 'Rules or reference', group: 'Process' },
  { id: 'plans', name: 'Schedules', group: 'Process' },
  { id: 'observed', name: 'Observed order', group: 'Process' },
  { id: 'fixed', name: 'Fixed', group: 'Selection' },
  { id: 'ran', name: 'Read back', group: 'Selection' },
  { id: 'found', name: 'Extended by findings', group: 'Selection' },
  { id: 'before', name: 'Known before', group: 'Selection' },
] as const;

export type ModeId = (typeof modes)[number]['id'];

export function Legend() {
  return (
    <p>
      {(Object.keys(mark) as Status[]).map(s => `${mark[s]} ${s}`).join('   ')}
    </p>
  );
}
