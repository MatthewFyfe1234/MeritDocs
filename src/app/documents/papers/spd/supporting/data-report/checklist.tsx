import type { CSSProperties, ReactNode } from 'react';

/** A highlight for a row or column: red for one still in question, grey for one set apart (the simulation), blue for
    a comparison with another method. */
export type Tone = 'red' | 'grey' | 'blue';
export const toneStyle: Record<Tone, CSSProperties> = {
  red: { color: '#b3261e' },
  grey: { color: '#8a8a8a' },
  blue: { color: '#3d7fc9' },
};
const tone = (t?: Tone) => (t ? toneStyle[t] : undefined);

/** The stages of dynamic scheduling (Vanhoucke), under which the checklist's rows fall, each a heading row. */
const stages = ['Plan', 'Forecasting & risk', 'Control'] as const;
export type Stage = (typeof stages)[number];

const PLAN = 'Plan', RISK = 'Forecasting & risk', CONTROL = 'Control';
const DESCRIPTORS = 'With descriptors', CONTEXT = 'With context', MIXED = 'Mixed context',
  EXTENSION = 'Extension', CONTRACTS = 'Contracts', ACCUMULATION = 'Accumulation';
/** Where Forecasting & risk's figures are scored: the whole project, or the step a row names. */
const PROJECT = 'Tested at project level', STEP = 'Tested at step level',
  DURING = 'Tested at project level, during progress', UNSCORED = 'The selection as it grows, and warnings';
/** The levels whose rows carry the figure columns. */
const SCORED = new Set([PROJECT, STEP, DURING]);

/** The concepts and claims every source is checked against, by stage; rows sharing a group sit indented under it.
    Forecasting runs from the process baseline, with neither descriptors nor context, through each added in turn, to mixed
    contexts, each context a forecast filtered on it; a sub row sits under the row before it. */
export const checklist: readonly {
  id: string; stage: Stage; group?: string; sub?: true; name: string; claim: string; tone?: Tone;
  /** In Forecasting & risk, where the rows' figures are scored, set on the first row of each. */
  level?: string;
  /** A row standing for the rest of an open-ended group, its claim shown as it is, never as a gap to fill; in a
      source, one row in its place for each entry keyed with its prefix that the checklist does not name. */
  open?: true; prefix?: string;
}[] = [
  { id: 'build', stage: PLAN, name: 'Authoring', claim: 'The domain translates into SPD’s master objects.' },
  { id: 'derivation', stage: PLAN, name: 'Derivation', claim: 'Each project’s selection derives the steps and order its records show.' },
  { id: 'contracts', stage: PLAN, group: CONTRACTS, name: 'Generation', claim: 'Each job’s contract is generated from the process and the trace.' },
  { id: 'job-whole', stage: PLAN, group: CONTRACTS, name: 'Continuity', claim: 'A step goes faster when the agent who did the step before it carries on.' },
  { id: 'selfselect', stage: PLAN, group: CONTRACTS, name: 'Self-selection', claim: 'Agents take work from the contracts offered rather than being assigned it.' },
  { id: 'selfselect-choice', stage: PLAN, group: CONTRACTS, sub: true, name: 'Choice', claim: 'Agents shown a contract’s forecasts take the work they are best placed for.' },
  { id: 'selfselect-outcome', stage: PLAN, group: CONTRACTS, sub: true, name: 'Outcome', claim: 'Self-selected work goes better than assigned work.' },
  { id: 'selfselect-bias', stage: PLAN, group: CONTRACTS, sub: true, name: 'Bias in the trace', claim: 'Self-selection biases the trace towards agents’ strengths.' },
  { id: 'allocation', stage: PLAN, group: CONTRACTS, name: 'Allocation from the trace', claim: 'The eligible agent the trace ranks first for a job does it better than the others eligible.' },
  { id: 'forecasting', stage: RISK, level: PROJECT, name: 'Process baseline', claim: 'Forecasts accumulated from each step’s past records, with no descriptors or context, are calibrated at the risk level set, and give the error the other factors are measured against.' },
  { id: 'selection', stage: RISK, name: 'Against reference class forecasting', claim: 'Forecasts built from each step’s records are more accurate than forecasts of the whole project from past projects’ totals.', tone: 'blue' },
  { id: 'metric-kind', stage: RISK, open: true, prefix: 'metric-', name: '… (other metrics)', claim: 'The model forecasts any metric the trace records, such as the materials a step uses or the carbon it emits, a category as its distribution over the categories.' },
  { id: 'descriptors', stage: RISK, group: DESCRIPTORS, name: 'Numerical descriptors', claim: 'Metrics of a step scale with associated numerical descriptor values.' },
  { id: 'descriptors-categorical', stage: RISK, group: DESCRIPTORS, name: 'Categorical descriptors', claim: 'Metrics of a step differ with associated categorical descriptor values.' },
  { id: 'materials', stage: RISK, group: DESCRIPTORS, name: 'Materials', claim: 'A product’s state before a step forecasts the materials the step uses, and their quantity.' },
  { id: 'dependent', stage: RISK, group: DESCRIPTORS, name: 'Dependent metrics', claim: 'A metric is forecast at the quantity of another it depends on (a dose and its response).' },
  { id: 'thinning', stage: RISK, group: DESCRIPTORS, name: 'Less history needed', claim: 'Forecasts built from each step’s records need fewer past projects than forecasts of the whole project.' },
  { id: 'transfer', stage: RISK, name: 'Transfer', claim: 'Steps shared across project types let a sparse type be forecast from the records of others.' },
  { id: 'along-paths', stage: RISK, group: ACCUMULATION, name: 'Along the path', claim: 'Elapsed values accumulated along the process forecast better than the steps’ sum, where steps overlap.' },
  { id: 'merge', stage: RISK, group: ACCUMULATION, name: 'At a merge', claim: 'At a step fed by several paths, the maximum taken over their distributions forecasts better than the critical path of medians.' },
  { id: 'sum-percentiles', stage: RISK, group: ACCUMULATION, name: 'A percentile of a sum', claim: 'Accumulating distributions is calibrated where summing the steps’ percentiles is too cautious.' },
  { id: 'correlated', stage: RISK, group: ACCUMULATION, name: 'Steps running together', claim: 'Where a project’s steps run long together, accumulating them as dependent is calibrated where accumulating them as independent is too narrow.' },
  { id: 'interaction', stage: RISK, group: ACCUMULATION, name: 'Co-selected nodes', claim: 'Co-selected nodes interact, so the additive forecast under-predicts them.' },
  { id: 'context-agent', stage: RISK, level: STEP, group: CONTEXT, name: 'Agent', claim: 'A step’s metric differs with the agent who does it.' },
  { id: 'context-tool', stage: RISK, group: CONTEXT, name: 'Tool', claim: 'A step’s metric differs with the tool it is done with.' },
  { id: 'context-material', stage: RISK, group: CONTEXT, name: 'Material', claim: 'A step’s metric differs with the material it uses.' },
  { id: 'context-hour', stage: RISK, group: CONTEXT, name: 'Time of day', claim: 'A step’s metric differs with the hour it is done.' },
  { id: 'context-other', stage: RISK, group: CONTEXT, open: true, prefix: 'context-', name: '… (other contexts)', claim: 'A step’s metric differs with other contexts, such as the weekday, a deadline, the client, the contract or the agent’s certification.' },
  { id: 'context-spread', stage: RISK, group: CONTEXT, name: 'A context’s own spread', claim: 'A context changes the spread of a step’s metric, and the change persists over time.' },
  { id: 'context-apart', stage: RISK, group: CONTEXT, name: 'Attribution', claim: 'The trace separates the effects of agent, tool and material.' },
  { id: 'exposure-level', stage: RISK, group: CONTEXT, name: 'Effects of exposure', claim: 'A context’s typical value and spread at a step change with its exposure, as an agent learns or a tool wears.' },
  { id: 'pooled', stage: RISK, group: MIXED, name: 'Cross-dimensional forecasts', claim: 'A step’s forecast draws on every context its records share (agent, tool, certificate, district), each weighted by what its records tell.' },
  { id: 'cold-start', stage: RISK, group: MIXED, name: 'Given forecasts and the first records', claim: 'Where the trace is thin, a given forecast mixed with the first projects’ records beats either alone.' },
  { id: 'unimodal', stage: RISK, name: 'Unimodal spread', claim: 'Once a step’s descriptors and context are accounted for, its spread around the forecast is unimodal; a spread still multimodal marks an incomplete relationship.' },
  { id: 'floors', stage: RISK, name: 'Eligibility criteria', claim: 'Criteria on an agent’s recorded exposure or performance admit agents who overrun less.' },
  { id: 'reforecast', stage: CONTROL, level: DURING, name: 'Steps completed', claim: 'Forecasts of the final duration or cost (EAC), updated as steps complete, are more accurate than one for the whole project.' },
  { id: 'progress-outputs', stage: CONTROL, name: 'Outputs delivered', claim: 'The outputs delivered show which inputs a step fed by several paths still waits on, sharpening its forecast.' },
  { id: 'progress-telemetry', stage: CONTROL, name: 'Telemetry', claim: 'Telemetry within a step reads its progress from the work itself, sharpening the forecast of what remains.' },
  { id: 'downstream', stage: CONTROL, level: STEP, name: 'Earlier steps’ context', claim: 'The context of an earlier step in the project (who did it, with what) bears on a later step’s forecast.' },
  { id: 'extension', stage: CONTROL, level: UNSCORED, group: EXTENSION, name: 'Selections deepen', claim: 'Selections deepen during execution, and earlier records stay valid.' },
  { id: 'reissue', stage: CONTROL, group: EXTENSION, name: 'Contracts re-issued', claim: 'Where extension changes a job’s steps, its contract re-offered from the grown selection is calibrated where the original runs over.' },
  { id: 'next-node', stage: CONTROL, group: EXTENSION, name: 'Likelihood of a further node', claim: 'The trace gives the likelihood of a further selection, given the current selection and its descriptors.' },
  { id: 'extension-effects', stage: CONTROL, group: EXTENSION, name: 'Effects on extension', claim: 'An agent’s findings or decisions extend the selection, adding steps downstream.' },
  { id: 'deviations', stage: CONTROL, name: 'Deviations', claim: 'Deviations are better read at the job or project level than at the step.' },
];

/** A group's claim, given once on its heading row where its rows share one. */
const groupClaims: Record<string, string> = {};

/** Each row's code, its stage's letter and its place in the stage (P1, F1, C1), for citing a row in the prose. */
const stageLetter: Record<Stage, string> = { Plan: 'P', 'Forecasting & risk': 'F', Control: 'C' };
const codes: Record<string, string> = Object.fromEntries(stages.flatMap(stage =>
  checklist.filter(t => t.stage === stage).map((t, i) => [t.id, `${stageLetter[stage]}${i + 1}`])));
/** A row's code by its id, as the prose cites it. */
export const codeOf = (id: TestId) => codes[id];

/** The checklist's rows under each stage, a level's and a group's name given before its first row. */
const byStage = stages.map(stage => ({
  stage,
  rows: checklist.filter(t => t.stage === stage).map((t, i, rows) => ({
    ...t, code: codes[t.id] as string | undefined, opensLevel: t.level,
    inLevel: rows.slice(0, i + 1).reverse().find(r => r.level)?.level,
    opensGroup: t.group && t.group !== rows[i - 1]?.group ? t.group : undefined,
  })),
}));
/** An open row's further row name, from its key: context-weekday reads Weekday, metric-cost Cost. */
const extraName = (key: string, prefix: string) => {
  const s = key.slice(prefix.length).replace(/-/g, ' ');
  return s.charAt(0).toUpperCase() + s.slice(1);
};
/** A level's heading row, across the table. */
const levelRow = (level: string, key: string) => (
  <tr key={key}>
    <td colSpan={3} style={{ borderTop: '1px solid #777', borderBottom: groupRule.borderTop, fontWeight: 600, fontSize: '9pt' }}>{level}</td>
  </tr>
);

/** A stage's heading row opens with a strong rule, a group's with a light one. */
const stageRule: CSSProperties = { borderTop: '1.5px solid #444', paddingTop: '2mm' };
const groupRule: CSSProperties = { borderTop: '0.5px solid #bbb' };
/** The status column, ruled either side so the table holds together down its length. */
/** The mark centred across the column and level with the first line of the row's text. */
const statusCol: CSSProperties = {
  textAlign: 'center', verticalAlign: 'top', borderLeft: '0.5px solid #bbb', borderRight: '0.5px solid #bbb',
};

/** A row's name cell, its code first, indented under its group, and further under the row before it. */
const nameCell = (t: { name: string; group?: string; sub?: true; code?: string }) => (
  <td style={t.sub ? { paddingLeft: '10mm' } : t.group ? { paddingLeft: '5mm' } : undefined}>
    {t.code && <span style={{ color: '#888', fontSize: '8pt', marginRight: '1.5mm' }}>{t.code}</span>}{t.name}
  </td>
);

export type TestId = string;

export type Status = 'tested' | 'partial' | 'not shown' | 'not testable';

/** A row's status and note; in Forecasting & risk, also its typical error (%) and share over at r = 0.8 (at the level
    its heading gives, a step row naming its step in the note). A comparison, with the factor's absence or another
    forecast, goes in the note with its label; a best band goes in the note, never a cell. */
export type ChecklistEntry = {
  status: Status; note: ReactNode; error?: number; over?: number; base?: false;
  /** The figure columns that cannot apply to the row, shown n/a: the row is tested by another measure than a typical
      error. A column left empty otherwise shows –, a figure that could be given and is not. */
  na?: readonly Figure[];
};
type Figure = 'error' | 'over';

/** Forecasting & risk's note cell: the figures, then the note, in fixed columns down the stage. */
const figuresGrid: CSSProperties = {
  display: 'grid', gridTemplateColumns: '11mm 11mm 1fr', columnGap: '1.5mm',
};
const figure: CSSProperties = { textAlign: 'center' };
/** Whatever is absent, greyed alike so the figures and the rows tested stand out: a row the source cannot test, a
    figure that cannot apply, a figure not given. */
const absent: CSSProperties = { color: '#aaa' };
const untestable = absent;
/** A figure column's heading in the header bar: small, and its lines kept apart where it wraps. */
const figureHead: CSSProperties = { ...figure, fontSize: '8pt', fontWeight: 400, lineHeight: 1.2 };
/** The checklist runs over several pages, so it breaks between rows rather than starting on a fresh page. */
const breakable: CSSProperties = { breakInside: 'auto' };

const pct = (n?: number) => (n === undefined ? '' : `${n}%`);
export type DatasetChecklist = Partial<Record<TestId, ChecklistEntry>>;

/** The same column widths for every status table: the item, its status, and the note taking the rest. The name's
    width is set on its heading too, which the browser holds to where the col alone gives way to wide notes. */
const nameWidth = '41mm';
const columns = (
  <colgroup>
    <col style={{ width: 'calc(24% - 10px)' }} />
    <col style={{ width: '6%' }} />
    <col />
  </colgroup>
);

/** Shown: tested and borne out. In part: at some steps or for some agents. Not shown: tested, not borne out. Not
    testable: the source cannot test it. */
const glyph = (inner: ReactNode) => (
  <svg viewBox="0 0 10 10" width="0.75em" height="0.75em"
    style={{ display: 'inline-block', width: '0.75em', height: '0.75em', margin: 0, verticalAlign: '-0.05em' }}
    fill="none" stroke="currentColor" strokeWidth={1.2}>{inner}</svg>
);
/** Drawn, not typed, so every mark is the same size whatever the font. */
const mark: Record<Status, ReactNode> = {
  tested: glyph(<circle cx={5} cy={5} r={4.2} fill="currentColor" />),
  partial: glyph(<><circle cx={5} cy={5} r={4.2} /><path d="M5 0.8 A4.2 4.2 0 0 0 5 9.2 Z" fill="currentColor" stroke="none" /></>),
  'not shown': glyph(<circle cx={5} cy={5} r={4.2} />),
  'not testable': glyph(<path d="M1.5 1.5 L8.5 8.5 M8.5 1.5 L1.5 8.5" />),
};
const label: Record<Status, string> = { tested: 'shown', partial: 'in part', 'not shown': 'not shown', 'not testable': 'not testable' };

/** The summary status of a set of entries, those not testable left aside (one item a source cannot test does not
    make the whole untestable): tested if all the rest are tested, partial if any is tested or partial, not shown
    otherwise, and absent where none is left. */
function summary(entries: ChecklistEntry[], note: string): ChecklistEntry | undefined {
  const rest = entries.filter(e => e.status !== 'not testable');
  if (!rest.length) return undefined;
  const status: Status = rest.every(e => e.status === 'tested') ? 'tested'
    : rest.some(e => e.status === 'tested' || e.status === 'partial') ? 'partial' : 'not shown';
  return { status, note };
}

/** A source's checklist with its Process baseline row derived from its factor entries, and a row per context from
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
export function Checklist({ entries, stage: only, metric }: { entries: DatasetChecklist; stage?: Stage; metric?: string }) {
  /** The metric the figures are on, across the figure columns above their headings. */
  const metricHead = metric && (
    <span style={{ ...figureHead, gridColumn: '1 / 3', borderBottom: groupRule.borderTop, paddingBottom: '0.5mm' }}>
      Primary metric: {metric}
    </span>
  );
  const note = (t: (typeof checklist)[number] & { inLevel?: string }, e?: ChecklistEntry) => {
    const text = e?.note ?? (t.open ? '' : <span className="paper-todo">{t.claim}</span>);
    /** In a stage with figure columns, a row without figures keeps its note in the note column, past the empty
        figure columns, so the notes line up down the table. */
    const figured = t.stage === RISK || t.stage === CONTROL;
    const unfigured = <div style={figuresGrid}><span /><span /><span>{text}</span></div>;
    if (!t.inLevel || !SCORED.has(t.inLevel) || (t.open && !e)) return figured ? unfigured : text;
    /** A figure, or, in grey with the other things absent, n/a where it cannot apply and – where it could be given
        and is not; nothing for an untestable row. */
    const cell = (f: Figure, value?: string) => {
      if (value !== undefined) return value;
      if (!e || e.status === 'not testable') return '';
      return e.na?.includes(f)
        ? <span style={{ ...absent, fontSize: '7.5pt' }}>n/a</span>
        : <span style={absent}>–</span>;
    };
    return (
      <div style={figuresGrid}>
        <span style={figure}>{cell('error', e?.error === undefined ? undefined : pct(e.error))}</span>
        <span style={figure}>{cell('over', e?.over === undefined ? undefined : e.over.toFixed(2))}</span>
        <span>{text}</span>
      </div>
    );
  };
  type Row = (typeof byStage)[number]['rows'][number];
  const row = (t: Row, e?: ChecklistEntry) => (
    <tr key={t.id} style={{ ...tone(t.tone), ...(e?.status === 'not testable' && untestable) }}>
      {nameCell(t)}
      <td style={statusCol}>{e ? mark[e.status] : ''}</td>
      <td>{note(t, e)}</td>
    </tr>
  );
  /** The source's entries beyond those the checklist names under an open row's prefix (further contexts, further
      metrics), each a row of its own in place of the open row. */
  const named = new Set(checklist.map(c => c.id));
  const extras = (prefix: string) => Object.keys(entries).filter(k => k.startsWith(prefix) && !named.has(k));
  return (
    <table style={breakable}>
      {columns}
      <thead>
        <tr>
          <th style={{ verticalAlign: 'bottom', width: nameWidth }}>Test</th>
          <th style={{ ...statusCol, verticalAlign: 'bottom' }}>Status</th>
          <th style={{ verticalAlign: 'bottom' }}>
            {only === RISK || only === CONTROL ? (
              <div style={{ ...figuresGrid, alignItems: 'end' }}>
                {metricHead}{metricHead && <span />}
                <span style={figureHead}>Typical error</span>
                <span style={figureHead}>Over at <em>r</em> 0.8</span>
                <span>Note</span>
              </div>
            ) : 'Note'}
          </th>
        </tr>
      </thead>
      <tbody>
        {byStage.filter(s => !only || s.stage === only).map(({ stage, rows }) => [
          !only && <tr key={stage}>
            <td style={stageRule}>{!only && <strong>{stage}</strong>}</td>
            <td style={{ ...stageRule, ...statusCol }} />
            <td style={stageRule}>
              {stage === RISK && (
                <div style={{ ...figuresGrid, fontSize: '8pt', color: '#666' }}>
                  {metricHead}{metricHead && <span />}
                  <span style={figure}>Typical error</span>
                  <span style={figure}>Over at <em>r</em> 0.8</span>
                  <span />
                </div>
              )}
            </td>
          </tr>,
          ...rows.flatMap(t => {
            const e = entries[t.id];
            return [
              t.opensLevel && levelRow(t.opensLevel, `level-${t.id}`),
              t.opensGroup && (
                <tr key={t.opensGroup}>
                  <td style={groupRule}><em>{t.opensGroup}</em></td>
                  <td style={{ ...groupRule, ...statusCol }} />
                  <td style={groupRule}>
                    {t.stage === RISK ? (
                      <div style={figuresGrid}>
                        <span /><span /><span />
                      </div>
                    ) : null}
                  </td>
                </tr>
              ),
              ...(t.prefix ? [
                // The open row stands for the source's further contexts or metrics: one row for each it tested.
                ...extras(t.prefix).map((k, n) => row({
                  ...t, id: k, name: extraName(k, t.prefix!), open: undefined, code: `${t.code}${String.fromCharCode(97 + n)}`,
                }, entries[k])),
                ...(e ? [row(t, e)] : []),
              ] : [row(t, e)]),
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
  /** A report drafted but its results not manually validated: kept with the unverified sources. */
  unverified?: true;
};

/** The claims across the verified sources (those whose report is written): each row's claim, marked by the best
    any shows, with the sources that test it in full and in part beneath. Given a stage, only that stage's rows,
    its heading left to the text around the table. */
export function Summary({ datasets, stage: only }: { datasets: Source[]; stage?: Stage }) {
  const named = datasets.filter(d => d.tone !== 'grey');
  const verified = named.filter(d => d.findings !== undefined && !d.unverified);
  const preliminary = named.filter(d => d.findings === undefined || d.unverified);
  const rowIds = new Set(checklist.map(c => c.id));
  /** A source's status on a row; on an open row, the best of its own entry and its further contexts or metrics,
      those the checklist does not name (weekday, deadline, cost and the like). */
  const statusOf = (d: Source, id: string): Status | undefined => {
    const entries = withDerived(d);
    const prefix = checklist.find(c => c.id === id)?.prefix;
    if (!prefix) return entries[id]?.status;
    const found = Object.entries(entries)
      .filter(([k]) => k === id || (k.startsWith(prefix) && !rowIds.has(k))).map(([, e]) => e?.status);
    return (['tested', 'partial', 'not shown', 'not testable'] as Status[]).find(s => found.includes(s));
  };
  const across = (id: string, among: Source[]) => {
    const by = (s: Status) => among.filter(d => statusOf(d, id) === s).map(d => d.name);
    const tested = by('tested'), partial = by('partial');
    const status: Status | undefined = tested.length ? 'tested' : partial.length ? 'partial'
      : by('not shown').length ? 'not shown' : by('not testable').length ? 'not testable' : undefined;
    return { status, tested, partial };
  };
  const line = (text: ReactNode, style?: CSSProperties) =>
    <div style={{ fontSize: '7.5pt', color: '#888', marginTop: '0.5mm', ...style }}>{text}</div>;
  const red = (n: ReactNode) => <span style={toneStyle.red}>{n}</span>;
  /** One line for a label (Shown in, In part): the validated sources with that status, then, in red, the
      unvalidated ones, so the two never take two lines. */
  const sourcesLine = (label: string, val: string[], unv: string[]) => {
    if (!val.length && !unv.length) return null;
    const allVal = verified.length > 0 && val.length === verified.length;
    const allUnv = preliminary.length > 0 && unv.length === preliminary.length;
    if (allVal && allUnv) return line(<>{label} all validated and {red('unvalidated')} sources.</>);
    const v = allVal ? 'all validated sources' : val.join(', ');
    const u = allUnv ? 'all unvalidated sources' : unv.join(', ');
    return line(<>{label} {v}{v && u ? ' and ' : ''}{u ? red(u) : ''}.</>);
  };
  return (
    <table style={breakable}>
      {columns}
      <thead>
        <tr>
          <th style={{ width: nameWidth }}>Claim</th>
          <th style={statusCol}>Status</th>
          <th style={{ textAlign: 'left' }}>Description</th>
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
            const a = across(t.id, verified);
            const p = across(t.id, preliminary);
            const shown = a.status === 'tested' || a.status === 'partial';
            return [
              t.opensLevel && levelRow(t.opensLevel, `level-${t.id}`),
              t.opensGroup && (
                <tr key={t.opensGroup}>
                  <td style={groupRule}><em>{t.opensGroup}</em></td>
                  <td style={{ ...groupRule, ...statusCol }} />
                  <td style={groupRule}>{groupClaims[t.opensGroup] ?? ''}</td>
                </tr>
              ),
              <tr key={t.id} style={tone(t.tone)}>
                {nameCell(t)}
                <td style={statusCol}>
                  {shown || !p.status || p.status === 'not testable' || p.status === 'not shown'
                    ? (a.status ? mark[a.status] : '')
                    : <span style={toneStyle.red}>{mark[p.status]}</span>}
                </td>
                <td style={{ textAlign: 'left' }}>
                  {t.claim}
                  {sourcesLine('Shown in', a.tested, p.tested)}
                  {sourcesLine('In part in', a.partial, p.partial)}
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

/** The marks; in the central report (preliminary), without the figures' notes. What red means is said once, in
    the central report's Section 2.1, as it is for the draft only. */
export function Legend({ preliminary }: { preliminary?: boolean }) {
  return (
    <p>
      {(Object.keys(mark) as Status[]).map(s => (
        <span key={s} style={{ marginRight: '1.2em', whiteSpace: 'nowrap' }}>{mark[s]} {label[s]}</span>
      ))}
      <span style={{ whiteSpace: 'nowrap' }}><span style={toneStyle.blue}>{glyph(<circle cx={5} cy={5} r={4.2} fill="currentColor" />)}</span> a comparison with another method</span>
      {!preliminary && (
        <>
          <br />
          In the figures, n/a: cannot apply; –: not yet given; <span style={absent}>grey</span>: absent, or a row the
          source cannot test.
        </>
      )}
    </p>
  );
}
