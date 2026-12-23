import { Bibliography, Cite, Figure, type CslItem, type PaperConfig } from '@/components/paper';
import snnReferences from '../../references.json';
import spdReferences from '../../../spd/references.json';

/** The paper's references, with the SPD paper's for the sources it cites, each id once. */
const references = [...snnReferences, ...spdReferences]
  .filter((r, i, all) => all.findIndex(o => o.id === r.id) === i) as CslItem[];
import { CENTRAL_REPORT, renderReport } from '../../../components/report-template';
import { Legend, Summary, type ChecklistSource, type Claim } from '../../../components/report-checklist';

/** The stages, from the paper's breakdown of production: run, improved and sustained. */
const RUN = 'Running', IMPROVE = 'Improving', SUSTAIN = 'Sustaining';
const stages = [RUN, IMPROVE, SUSTAIN];

/** What each source is checked for: that what the network acts on can be observed in the records. Grey rows point to
 *  another paper's reports rather than being tested here. A draft row is faded until reviewed: delete its draft flag
 *  once it is. */
const claims: Claim[] = [
  { id: 'spd', stage: RUN, name: 'Planning, forecasting and control', claim: 'Shown in the SPD data reports, not tested again here.', tone: 'grey', draft: true },
  { id: 'priorities', stage: RUN, name: 'Choice by priorities', claim: 'Agents and methods chosen under one set of priorities deliver them, against those chosen under another.', draft: true },
  { id: 'risk', stage: RUN, name: 'Choice by risk', claim: 'Choosing at a set risk level shows its effect on far overruns, and its price.', draft: true },
  { id: 'all-rounder', stage: RUN, name: 'No all-rounder', claim: 'The agents best on one metric are not those best on another, so the choice depends on the priorities.', draft: true },
  { id: 'matching', stage: RUN, group: 'Choice by record', name: 'Top agents stay ahead', claim: 'Agents ranked best on earlier records stay ahead on later ones, about as forecast.', draft: true },
  { id: 'crowded', stage: RUN, group: 'Choice by record', name: 'Shared demand for agents', claim: 'The gain from choosing by record holds, in part, when every project wants the same agents.', draft: true },
  { id: 'step-specific', stage: RUN, group: 'Choice by record', name: 'Strengths by step', claim: 'An agent’s strength is specific to a step, or to its harder cases, rather than general.', draft: true },
  { id: 'handovers', stage: RUN, group: 'Choice by record', name: 'Handovers and pairs', claim: 'Who an agent receives the work from, and who it works with, bear on its metrics beyond their separate records.', draft: true },
  { id: 'demand', stage: RUN, name: 'Demand for skills', claim: 'The records forecast which skills will be needed.', draft: true },
  { id: 'fits', stage: RUN, name: 'Fits at a step', claim: 'A richer fit at a step, such as a neural network, forecasts better where its records are many.', draft: true },
  { id: 'local', stage: RUN, name: 'Local learning', claim: 'Each step forecasts from its own records, with little left to pass between steps.', draft: true },
  { id: 'surrogate', stage: RUN, name: 'Late outcomes', claim: 'An intermediate measure goes with a late outcome, so the outcome can be read before it arrives.', draft: true },

  { id: 'room', stage: IMPROVE, name: 'Room by kind', claim: 'A step’s time splits into case mix and room for diffusion, optimisation and innovation.', draft: true },
  { id: 'step-spread', stage: IMPROVE, group: 'Optimising', name: 'Where to optimise', claim: 'Steps differ in how much of their spread is unexplained, and the order holds.', draft: true },
  { id: 'improve-where', stage: IMPROVE, group: 'Optimising', name: 'Where improvement pays', claim: 'The gain from improving a step can be read from where its time lies.', draft: true },
  { id: 'agents', stage: IMPROVE, group: 'Optimising', name: 'Agents’ differences', claim: 'Agents differ consistently at a step, beyond the work they are given.', draft: true },
  { id: 'decline', stage: IMPROVE, group: 'Optimising', name: 'Decline at its step', claim: 'A decline shows at the step where it arises before it shows in project totals.', draft: true },
  { id: 'fault', stage: IMPROVE, group: 'Optimising', name: 'Faults traced', claim: 'A fault is traced to the kind of cause that made it: agent, place, tool or material.', draft: true },
  { id: 'several', stage: IMPROVE, group: 'Optimising', name: 'Trouble over several records', claim: 'A watch over several records catches trouble that one record cannot, at the same rate of false alarms.', draft: true },
  { id: 'credit', stage: IMPROVE, group: 'Innovating', name: 'Gains credited', claim: 'A gain from a recorded practice is credited to the step it lands on.', draft: true },
  { id: 'credit-back', stage: IMPROVE, group: 'Innovating', name: 'Credit backwards', claim: 'Outcomes credited to the earlier steps that bear on them hold between halves of the records.', draft: true },
  { id: 'method-effect', stage: IMPROVE, group: 'Innovating', name: 'A method’s effect from practice', claim: 'A method’s effect on outcomes is read from routine records, given the case’s descriptors.', draft: true },
  { id: 'option-added', stage: IMPROVE, group: 'Innovating', name: 'Options added', claim: 'An option added to the network leaves the forecasts already there unchanged.', draft: true },
  { id: 'new-method', stage: IMPROVE, group: 'Innovating', name: 'A new method’s risk', claim: 'The risk of a new method shows in the spread of its first records.', draft: true },
  { id: 'diffusion', stage: IMPROVE, group: 'Diffusing', name: 'Practice spreading', claim: 'A practice’s spread across agents and units shows in the trace.', draft: true },
  { id: 'spread-gain', stage: IMPROVE, group: 'Diffusing', name: 'Spread with its gain', claim: 'A practice’s spread shows together with its gain.', draft: true },
  { id: 'contact', stage: IMPROVE, group: 'Diffusing', name: 'Spread through contact', claim: 'A practice passes between those who work together.', draft: true },

  { id: 'hardening', stage: SUSTAIN, name: 'Practice hardening', claim: 'A slowing of practice with tenure or the organisation’s size shows at the step.', draft: true },
  { id: 'alignment', stage: SUSTAIN, name: 'Alignment as groups grow', claim: 'An agent’s step rating holds as the group grows, where the whole-project rating falls. Shown in the TBP reports.', tone: 'grey', draft: true },
  { id: 'commons', stage: SUSTAIN, group: 'Knowledge kept', name: 'Shared trace', claim: 'Pooled records forecast a party’s work better than its own past.', draft: true },
  { id: 'rare-harm', stage: SUSTAIN, group: 'Knowledge kept', name: 'Rare harm', claim: 'Rare harm shows in pooled records where a party’s own are too few.', draft: true },
  { id: 'kept', stage: SUSTAIN, group: 'Knowledge kept', name: 'Learning kept', claim: 'What was learned in one period forecasts the next.', draft: true },
  { id: 'leavers', stage: SUSTAIN, group: 'Knowledge kept', name: 'Knowledge lost', claim: 'The effect of a departure shows in the work that follows.', draft: true },
  { id: 'learning-curve', stage: SUSTAIN, group: 'Knowledge kept', name: 'Continual learning', claim: 'Forecasts improve as records accumulate.', draft: true },
  { id: 'wrong-start', stage: SUSTAIN, group: 'Knowledge kept', name: 'Records correct a wrong start', claim: 'A step’s first estimate, set wrong, is corrected as its records arrive.', draft: true },
  { id: 'weights-hold', stage: SUSTAIN, group: 'Knowledge kept', name: 'Weights hold', claim: 'What a descriptor is found to do in one part of the records holds in another.', draft: true },
  { id: 'outcome-effects', stage: SUSTAIN, group: 'Knowledge kept', name: 'Agents’ outcome effects hold', claim: 'Agents’ effects on outcomes hold between halves of the records, where outcomes are many.', draft: true },
  { id: 'shock', stage: SUSTAIN, name: 'A shock seen', claim: 'A sudden change in conditions shows in the work, against the period before.', draft: true },
];

/** The sources suited to SNN's tests, none marked yet, their reports to follow. */
const sources: ChecklistSource[] = [
  'MIMIC-IV', 'Courts', 'SF buildings', 'NYC trees', 'Washington', 'Taipei', 'Mines', 'Mapping', 'Moodle',
].map(name => ({ name, checklist: {}, preliminary: true }));

/** A draft row, faded until reviewed. */
const draft = { opacity: 0.45 } as const;
const nowrap = { whiteSpace: 'nowrap' } as const;
const todoCite = <span className="paper-todo">[cite]</span>;

/** The sources at a glance, after the SPD central report's first table. Parties: those whose records are pooled;
 *  Span: the years the records cover; Further metrics: what is recorded beside time. Counts not yet checked are –. */
const sourcesTable = (
  <Figure table caption="The sources at a glance. Parties: those whose records are pooled. Further metrics: what is recorded beside time. Draft: counts, spans and citations to check.">
    <style>{'.paper-sources th, .paper-sources td { padding-left: 1mm; padding-right: 1mm; }'}</style>
    <table className="paper-sources">
      <thead>
        <tr>
          <th>Source</th><th>Domain</th><th>Project unit</th><th>Projects</th><th>Steps</th><th>Agents</th>
          <th>Parties</th><th>Span</th><th>Further metrics</th>
        </tr>
      </thead>
      <tbody>
        <tr style={draft}><td style={nowrap}>MIMIC-IV <Cite id={['johnson2024mimic', 'johnson2023mimic']} /></td><td>hospital care</td><td>admission</td><td>10,000</td><td>130</td><td>3,336</td><td>units</td><td>2008 to 2022, banded</td><td>death, readmission</td></tr>
        <tr style={draft}><td style={nowrap}>Courts (SCALES) <Cite id="schwartz2024" /></td><td>federal civil cases</td><td>case</td><td>14,958</td><td>10</td><td>5,935</td><td>judges, attorneys’ firms</td><td>–</td><td>motion granted</td></tr>
        <tr style={draft}><td style={nowrap}>SF buildings (DBI) <Cite id="datasf-permits" /></td><td>building permits</td><td>permit</td><td>27,874</td><td>6</td><td>3,730</td><td>contractors’ firms</td><td>–</td><td>failed inspection, later defect</td></tr>
        <tr style={draft}><td style={nowrap}>NYC trees (ForMS) {todoCite}</td><td>tree work</td><td>planting space</td><td>–</td><td>–</td><td>–</td><td>boroughs, contracts</td><td>2017 to 2019 orders</td><td>later defect, tree survival</td></tr>
        <tr style={draft}><td style={nowrap}>Washington {todoCite}</td><td>public building works</td><td>contract</td><td>13,018</td><td>–</td><td>–</td><td>agencies, firms</td><td>2019 to 2024</td><td>none</td></tr>
        <tr style={draft}><td style={nowrap}>Taipei {todoCite}</td><td>building permits</td><td>building</td><td>–</td><td>–</td><td>–</td><td>contractors, designers</td><td>2001 to 2019</td><td>slow occupancy approval</td></tr>
        <tr style={draft}><td style={nowrap}>Mines (MSHA) <Cite id="msha-data" /></td><td>mine safety</td><td>inspection</td><td>36,709</td><td>4</td><td>9,474</td><td>mines, operators</td><td>–</td><td>violations, penalties</td></tr>
        <tr style={draft}><td style={nowrap}>Mapping (HOT) <Cite id="hot-tasking" /></td><td>mapping</td><td>task</td><td>2,486</td><td>2</td><td>1,063</td><td>projects</td><td>–</td><td>invalidated tasks</td></tr>
        <tr style={draft}><td>Moodle (TAWOS) <Cite id="tawosi2022" /></td><td>software issues</td><td>issue</td><td>16,400</td><td>4</td><td>236</td><td>one project</td><td>–</td><td>failed review or test</td></tr>
      </tbody>
    </table>
  </Figure>
);

/** Supporting reports for the SNN paper: a central report combining one report per data source, all in the shared
 *  template (components/report-template.tsx). Only the central report so far. */
const centralReport: PaperConfig = {
  title: 'SNN data reports: coverage',
  authors: ['Matthew Fyfe'],
  date: 'January 2027',
  numbered: true,
  citationStyle: 'numeric',
  exportFilename: 'Merit-SNN-Data-Coverage.pdf',
  references,
  content: (
    <>
      {renderReport(CENTRAL_REPORT, {
        data: { parts: { source: sourcesTable } },
        findings: { lead: <Legend preliminary /> },
        findingGroups: stages.map(s => [s, (
          <Figure table breakable caption={`The claims at ${s}.`}>
            <Summary claims={claims} sources={sources} stage={s} />
          </Figure>
        )]),
      })}
      <Bibliography />
    </>
  ),
};

/** The SNN paper's supporting reports, keyed by their ?doc= key. */
export const snnReports: Record<string, PaperConfig> = {
  'snn-data-coverage': centralReport,
};
