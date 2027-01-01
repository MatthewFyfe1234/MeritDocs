import { Bibliography, Cite, Figure, type CslItem, type PaperConfig } from '@/components/paper';
import snnReferences from '../../references.json';
import spdReferences from '../../../spd/references.json';

/** The paper's references, with the SPD paper's for the sources it cites, each id once. */
const references = [...snnReferences, ...spdReferences]
  .filter((r, i, all) => all.findIndex(o => o.id === r.id) === i) as CslItem[];
import { CENTRAL_REPORT, SOURCE_REPORT, renderReport } from '../../../components/report-template';
import { Checklist, Legend, Summary, type ChecklistSource, type Claim, type SourceChecklist } from '../../../components/report-checklist';

/** The stages, from the paper's breakdown of production: run, improved and sustained. */
const RUN = 'Running', IMPROVE = 'Improving', SUSTAIN = 'Sustaining';
const stages = [RUN, IMPROVE, SUSTAIN];

/** What each source is checked for: that what the network acts on can be observed in the records. Grey rows point to
 *  another paper's reports rather than being tested here. A draft row is faded until reviewed: delete its draft flag
 *  once it is. */
const claims: Claim[] = [
  { id: 'spd', stage: RUN, name: 'Planning, forecasting and control', claim: 'Shown in the SPD data reports, not tested again here.', tone: 'grey', draft: true },
  { id: 'fits', stage: RUN, group: 'The network', name: 'Fits at a step', claim: 'A richer fit at a step, such as a neural network, forecasts better where its records are many.', draft: true },
  { id: 'structure', stage: RUN, group: 'The network', name: 'The process’s structure', claim: 'Forecasts carried along the process forecast the whole project better than forecasts without it.', draft: true },
  { id: 'local', stage: RUN, group: 'The network', name: 'Local learning', claim: 'Each step forecasts from its own records, with little left to pass between steps.', draft: true },
  { id: 'capability', stage: RUN, group: 'The network', name: 'Capability', claim: 'A step’s forecast spread against its tolerance gives the share out of tolerance.', draft: true },
  { id: 'surrogate', stage: RUN, group: 'The network', name: 'Late outcomes', claim: 'An intermediate measure goes with a late outcome, so the outcome can be read before it arrives.', draft: true },
  { id: 'contexts', stage: RUN, group: 'Attribution', name: 'Contexts', claim: 'A step’s metric differs with the context, and the difference holds between halves of the records.', draft: true },
  { id: 'context-agent', stage: RUN, group: 'Attribution', sub: true, name: 'Agent', claim: 'A step’s metric differs with the agent who does it.', draft: true },
  { id: 'context-tool', stage: RUN, group: 'Attribution', sub: true, name: 'Tool', claim: 'A step’s metric differs with the tool it is done with.', draft: true },
  { id: 'context-material', stage: RUN, group: 'Attribution', sub: true, name: 'Material', claim: 'A step’s metric differs with the material it uses.', draft: true },
  { id: 'context-hour', stage: RUN, group: 'Attribution', sub: true, name: 'Time of day', claim: 'A step’s metric differs with the hour it is done.', draft: true },
  { id: 'context-other', stage: RUN, group: 'Attribution', sub: true, name: '… (other contexts)', claim: 'A step’s metric differs with other contexts, such as the weekday or a deadline.', draft: true },
  { id: 'volume', stage: RUN, group: 'Attribution', name: 'Records needed', claim: 'A context’s effect holds between halves of the records once it has enough of them, and the number can be read.', draft: true },
  { id: 'mixing', stage: RUN, group: 'Attribution', name: 'Told apart', claim: 'The effects of contexts are told apart where they vary independently in the records.', draft: true },
  { id: 'risk-attribution', stage: RUN, group: 'Attribution', name: 'Its own spread', claim: 'A context’s spread, not only its typical value, holds between halves of the records.', draft: true },
  { id: 'development', stage: RUN, group: 'Attribution', name: 'Development', claim: 'A context’s record at a step changes with its exposure, as an agent trains or a tool wears.', draft: true },
  { id: 'sparse', stage: RUN, group: 'Attribution', name: 'Sparse contexts', claim: 'A context with few records is read better by mixing its own with everyone’s than by either alone.', draft: true },
  { id: 'step-specific', stage: RUN, group: 'Attribution', name: 'By step', claim: 'A context’s strength is specific to a step, or to its harder cases, rather than general.', draft: true },
  { id: 'handovers', stage: RUN, group: 'Attribution', name: 'Combinations', claim: 'Contexts together, such as who hands on the work and who receives it, bear on a metric beyond their separate records.', draft: true },
  { id: 'matching', stage: RUN, group: 'Choice by priorities', name: 'Top agents stay ahead', claim: 'Agents ranked best on earlier records stay ahead on later ones, about as forecast.', draft: true },
  { id: 'all-rounder', stage: RUN, group: 'Choice by priorities', name: 'No all-rounder', claim: 'The agents best on one metric are not those best on another, so the choice depends on the priorities.', draft: true },
  { id: 'priorities', stage: RUN, group: 'Choice by priorities', name: 'Choice beats a placebo', claim: 'Agents picked under the resolved priorities do better on them later than a random pick from the eligible agents.', draft: true },
  { id: 'risk', stage: RUN, group: 'Choice by priorities', name: 'Choice by risk', claim: 'Choosing at a set risk level shows its effect on far overruns, and its price.', draft: true },
  { id: 'demand', stage: RUN, group: 'Resource planning', name: 'Demand for contexts', claim: 'The records forecast which contexts will be in demand.', draft: true },
  { id: 'demand-trends', stage: RUN, group: 'Resource planning', name: 'Demand trends', claim: 'Rising and falling demand for a context shows in the trace before it peaks.', draft: true },
  { id: 'stock', stage: RUN, group: 'Resource planning', name: 'Stock', claim: 'The materials the steps will use are forecast from the needs in the pipeline, setting stock levels.', draft: true },
  { id: 'crowded', stage: RUN, group: 'Resource planning', name: 'Capacity', claim: 'The gain from choosing by record holds, in part, when every project wants the same agents.', draft: true },
  { id: 'supply', stage: RUN, group: 'Resource planning', name: 'Supply against demand', claim: 'The records show where demand will outrun the contexts available.', draft: true },

  { id: 'step-spread', stage: IMPROVE, group: 'Optimising', name: 'Where to optimise', claim: 'Steps differ in how much of their spread is unexplained, and the order holds.', draft: true },
  { id: 'improve-where', stage: IMPROVE, group: 'Optimising', name: 'Where improvement pays', claim: 'The gain from improving a step can be read from where its time lies.', draft: true },
  { id: 'agents', stage: IMPROVE, group: 'Optimising', name: 'Agents’ differences', claim: 'Agents differ consistently at a step, beyond the work they are given.', draft: true },
  { id: 'fault', stage: IMPROVE, group: 'Optimising', name: 'Faults traced', claim: 'A fault is traced to the kind of cause that made it: agent, place, tool or material.', draft: true },
  { id: 'lineage', stage: IMPROVE, group: 'Optimising', name: 'Outcomes traced along the lineage', claim: 'An outcome measured late is traced to the step that set it and the agents who did it, through what each step received.', draft: true },
  { id: 'room', stage: IMPROVE, group: 'Innovating', name: 'Room for innovation', claim: 'A step’s time splits into case mix and room for diffusion, optimisation and innovation, the spread no descriptor or context explains.', draft: true },
  { id: 'method-effect', stage: IMPROVE, group: 'Innovating', name: 'An innovation’s effect', claim: 'An implemented innovation’s effect on outcomes is read from routine records, given the case’s descriptors.', draft: true },
  { id: 'trial', stage: IMPROVE, group: 'Innovating', name: 'Trialled beside the incumbent', claim: 'A change’s gain, read against the work it replaces over the same period, differs from a reading before and after it.', draft: true },
  { id: 'credit', stage: IMPROVE, group: 'Innovating', name: 'Gains credited', claim: 'A gain from a recorded practice is credited to the step it lands on.', draft: true },
  { id: 'credit-back', stage: IMPROVE, group: 'Innovating', name: 'Credit backwards', claim: 'Outcomes credited to the earlier steps that bear on them hold between halves of the records.', draft: true },
  { id: 'option-added', stage: IMPROVE, group: 'Innovating', name: 'Options added', claim: 'An option added to the network leaves the forecasts already there unchanged.', draft: true },
  { id: 'new-method', stage: IMPROVE, group: 'Innovating', name: 'A new option’s risk', claim: 'The risk of a new option shows in the spread of its first records.', draft: true },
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
  { id: 'forgetting', stage: SUSTAIN, group: 'Knowledge kept', name: 'Learning without forgetting', claim: 'Learning new work leaves the forecasts of steps it does not touch unchanged, and the kept trace protects those it does.', draft: true },
  { id: 'wrong-start', stage: SUSTAIN, group: 'Knowledge kept', name: 'Records correct a wrong start', claim: 'A step’s first estimate, set wrong, is corrected as its records arrive.', draft: true },
  { id: 'weights-hold', stage: SUSTAIN, group: 'Knowledge kept', name: 'Weights hold', claim: 'What a descriptor is found to do in one part of the records holds in another.', draft: true },
  { id: 'outcome-effects', stage: SUSTAIN, group: 'Knowledge kept', name: 'Agents’ outcome effects hold', claim: 'Agents’ effects on outcomes hold between halves of the records, where outcomes are many.', draft: true },
  { id: 'decline', stage: SUSTAIN, group: 'Monitoring and correction', name: 'Decline at its step', claim: 'A decline shows at the step where it arises before it shows in project totals.', draft: true },
  { id: 'several', stage: SUSTAIN, group: 'Monitoring and correction', name: 'Trouble over several records', claim: 'A watch over several records catches trouble that one record cannot, at the same rate of false alarms.', draft: true },
  { id: 'shock', stage: SUSTAIN, group: 'Monitoring and correction', name: 'A shock seen', claim: 'A sudden change in conditions shows in the work, against the period before.', draft: true },
  { id: 'early-warning', stage: SUSTAIN, group: 'Monitoring and correction', name: 'Early warning', claim: 'A deviation at an earlier step warns of a fault at a later one before it happens.', draft: true },
  { id: 'intervention', stage: SUSTAIN, group: 'Monitoring and correction', name: 'Intervention timing', claim: 'A context’s decline is forecast ahead to the point it needs intervention.', draft: true },
  { id: 'corrective', stage: SUSTAIN, group: 'Monitoring and correction', name: 'Corrective actions assessed', claim: 'An intervention’s effect shows in the records after it, against like records.', draft: true },
  { id: 'recommended', stage: SUSTAIN, group: 'Monitoring and correction', name: 'Actions recommended', claim: 'Past interventions’ records rank the actions for a new deviation.', draft: true },
];

/** The LLM production source's checklist, from data/llm/llm-training/SNN.md (test numbers in brackets). Draft: every
 *  mark to review. Claims with no test are left out. */
const llmChecklist: SourceChecklist = {
  // Running
  priorities: { status: 'partial', result: 'regret 0.12', against: 'random 0.53', n: '416 models', note: 'Choosing for two parties on UGI, on the front at 10 of 11 weights, an easy case (100); on MLPerf’s time and energy, regret 0.13 against the rule’s 0.22, on the actual front at none (32).' },
  risk: { status: 'not testable', result: '−23%', against: '−82% to +108%', n: '23 organisations', note: 'The bad day, choosing at a set risk: every interval spans zero by far.' },
  'all-rounder': { status: 'partial', result: '−0.17', against: '−0.50 to +0.18', n: '100 owners', note: 'Owners quick at uploading are not those making the better models; time and energy at Train trade off (−0.85), but the scores rise together (+0.51) (27).' },
  matching: { status: 'partial', result: '−1.70 log days', against: '−1.89 to −1.48', n: '971 quantisers', note: 'Quantisers chosen on their earlier half stay quicker (123); MLPerf organisations’ minutes hold (+0.80, 16 agents), but the matching gain forecast 0% and realised 53%.' },
  crowded: { status: 'not testable', n: '6 agents', note: 'Rated in both halves, too few.' },
  'step-specific': { status: 'not testable', n: '6 agents', note: 'With 10 or more at two steps, too few. By size band, the quickest stay quicker at 3 to 13 billion parameters (−0.94 in log), not at 70 billion or more (−0.02).' },
  handovers: { status: 'not shown', result: '92%', against: 'shuffles, 95% set', n: '5 owners', note: 'The base’s owner on the child’s IFEval change (31).' },
  fits: { status: 'partial', result: '21%', against: 'model 33%', n: '1,500 steps', note: 'A network at the step, on IFEval (MMLU-PRO 18% against 31%); on minutes level, 45% against 48%.' },
  structure: { status: 'partial', result: '19%', against: 'no process 53%', n: '209 projects', note: 'Against a plain network level on MLPerf (34% both, 38), far behind with the hub’s Upload; links to the wrong base multiply the copy’s error 2.6 to 5.3 times (13).' },
  local: { status: 'partial', result: '104%', against: 'meeting 0%', note: 'The steps’ share of the overruns; but trained end to end the whole is forecast better (150.5% against 198.1%).' },
  surrogate: { status: 'shown', result: '+0.11', against: '+0.07 to +0.15', n: '2,247 runs', note: 'A run’s first loss with its later evaluations, and with its minutes +0.10: a small effect.' },
  // Improving
  room: { status: 'partial', result: '96%', against: 'the rest 4%', note: 'The case’s share at Train; between organisations 9% of the rest, their order reversing (−0.29), so no room for diffusion; optimisation 3%, innovation 97%.' },
  'step-spread': { status: 'shown', result: '83.9%', against: 'Initialise 9.9%, Evaluate 6.2%', n: '2,247 runs', note: 'Train’s share of the unexplained minutes, first in each half (p 0.005); with the hub, Upload nearly all.' },
  agents: { status: 'partial', result: '+0.76', against: '+0.72 to +0.79', n: '971 quantisers', note: 'Quantisers’ speed between halves; who fine-tunes sets willingness, above all shuffles (34); MLPerf organisations hold largely as like cases do.' },
  decline: { status: 'not shown', result: '3% to 13%', against: 'planted', note: 'Planted declines caught, Upload’s spread hiding them.' },
  fault: { status: 'partial', result: '+0.88', against: 'shuffles, p 0.01', n: '233 units', note: 'The chip between halves, the organisation held; the organisation +0.47 (117); the host and software stack move the time a few percent at most.' },
  lineage: { status: 'shown', result: '+0.19', against: '+0.11 to +0.27', n: '66 models', note: 'A top W/10 model’s largest rise at a safeguard-removing step, beyond its share (86); removal passes down 12.5 to 51.5 times (16, 19); on IFEval the base outweighs the tuning (28, 35).' },
  several: { status: 'not shown', note: 'One record against several: neither finds a fault.' },
  trial: { status: 'partial', result: '1.53 times', against: 'before and after', n: '58 variants', note: 'How far the period moves a variant’s reading; before and after reads it 10% or more better in 69%, GB200 at 0.29 of those before against 0.32 of its period’s others. Not predicted, so a lead.' },
  credit: { status: 'shown', result: '+0.35', against: '+0.17 to +0.65', n: '154 models', note: 'The removal flag carries three quarters of what the descriptors add to W/10 (45); a merge’s recipe beats its parents’ mean on 4 of 6 scores (80).' },
  'credit-back': { status: 'partial', result: '+0.26', against: 'p 0.07', n: '34 owners', note: 'Owners’ effects on the six scores’ average; alone, 5 of 6 hold (+0.34 to +0.52).' },
  'method-effect': { status: 'partial', result: '−2.89', against: 'copy, −5.41 to −0.48', n: '197 models', note: 'A fine-tune’s datasets on its IFEval, in points (40); its settings and loss go with the change (78, 79); not readable forward in time (41).' },
  'option-added': { status: 'shown', result: '0', against: 'network 0.10', n: '604 projects', note: 'The model unmoved by Merge’s records added; merges cut from the past leave other forecasts identical, by construction (69).' },
  'new-method': { status: 'shown', result: '0.155', against: 'available 0.036', n: '13 runs', note: 'Preview systems’ distance from like runs, in log minutes (103); new architectures 0.61 against 0.27 (115).' },
  diffusion: { status: 'partial', result: '8 of 15', against: 'logistic', n: '15 techniques', note: 'Monthly shares of active owners; most rise and fall, 11 below 70% of their peak (129).' },
  'spread-gain': { status: 'partial', result: '+2.65', against: '+1.15 to +4.50', n: '18 models', note: 'Abliteration’s W/10 gain for owners new to it (36); builders take better-scored bases a little more (+0.12) (95); most methods spread within their owner (29).' },
  contact: { status: 'not shown', result: '+0.89', against: 'placebo +1.49', n: '1,957 contacts', note: 'Contact with a later adopter reads as much as with a present one, on removal and GGUF (119, 125, 134).' },
  // Sustaining
  hardening: { status: 'not testable', result: '−31.1%', against: 'across +8.5%', n: '22 agents', note: 'Per doubling of size within agents; the planted check failed.' },
  commons: { status: 'partial', result: '30%', against: 'own 20%', n: '21 organisations', note: 'Mixed records on minutes, everyone’s 36%; on the scores most of the gain comes with the first 10% of others’, no interval clear of zero (14).' },
  'rare-harm': { status: 'partial', result: '+0.329', against: '+0.318 to +0.341', note: 'Pooled records forecasting removal (0.7% of models) for an owner with no past; from its first model its own record is better (128); hazardous answers not screened (85).' },
  kept: { status: 'shown', result: '+0.94', against: 'shuffles, p 0.01', n: '6 chips', note: 'A chip’s effect on earlier rounds holds on later ones (124); a base’s earlier fine-tunes show which subtasks the next moves, 4 of 4 (107).' },
  forgetting: { status: 'partial', note: 'An added option leaves the model’s forecasts unmoved; with one kind learnt first, nothing is forgotten, but nor was it forecast better.' },
  'wrong-start': { status: 'not shown', n: '200 records', note: 'A prior at half or twice the true level is not as good as a right one, except adjusted at k 5 from twice.' },
  'weights-hold': { status: 'partial', result: '72%', against: 'random halves 83%', n: '85 weights', note: 'Weights keeping their sign by date; by organisation 50%.' },
  'outcome-effects': { status: 'partial', result: '+0.49 to +0.75', against: 'p 0.01 to 0.06', note: 'Which owners make weak models holds between halves; their effects hold on 5 of 6 scores alone, not their average.' },
  shock: { status: 'not testable', result: '−2.7 to −6.8 s.e.', against: 'placebo −3.6 to −8.4', note: 'Minutes after Llama 3’s release; the placebo half a year on does the same.' },
};

/** The sources suited to SNN's tests, their reports to follow; each source report's checklist feeds the summary. */
const sources: ChecklistSource[] = [
  'Courts', 'SF buildings', 'Mines', 'MIMIC-IV',
].map(name => ({ name, checklist: {}, preliminary: true as const }))
  .concat([{ name: 'LLM production', checklist: llmChecklist, preliminary: true }]);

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
        <tr style={draft}><td style={nowrap}>Courts (SCALES) <Cite id="schwartz2024" /></td><td>federal civil cases</td><td>case</td><td>14,958</td><td>10</td><td>5,935</td><td>judges, attorneys’ firms</td><td>–</td><td>motion granted</td></tr>
        <tr style={draft}><td style={nowrap}>SF buildings (DBI) <Cite id="datasf-permits" /></td><td>building permits</td><td>permit</td><td>27,874</td><td>6</td><td>3,730</td><td>contractors’ firms</td><td>–</td><td>failed inspection, later defect</td></tr>
        <tr style={draft}><td style={nowrap}>Mines (MSHA) <Cite id="msha-data" /></td><td>mine safety</td><td>inspection</td><td>36,709</td><td>4</td><td>9,474</td><td>mines, operators</td><td>–</td><td>violations, penalties</td></tr>
        <tr style={draft}><td style={nowrap}>MIMIC-IV <Cite id={['johnson2024mimic', 'johnson2023mimic']} /></td><td>hospital care</td><td>admission</td><td>10,000</td><td>130</td><td>3,336</td><td>units</td><td>2008 to 2022, banded</td><td>death, readmission</td></tr>
        <tr style={draft}><td style={nowrap}>LLM production {todoCite}</td><td>language models</td><td>model, or training run</td><td>6,732</td><td>9</td><td>1,482</td><td>model owners, submitting organisations</td><td>2023 to 2025</td><td>six benchmark scores, safeguards removed</td></tr>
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

/** The LLM production source report, in the shared template, every part still to do. */
const llmReport: PaperConfig = {
  title: 'SNN data reports: LLM production',
  authors: ['Matthew Fyfe'],
  date: 'January 2027',
  numbered: true,
  citationStyle: 'numeric',
  exportFilename: 'Merit-SNN-Data-LLM.pdf',
  references,
  content: (
    <>
      {renderReport(SOURCE_REPORT, {
        findings: { lead: <Legend /> },
        findingGroups: stages.map(s => [s, (
          <Figure table breakable caption={`The claims at ${s}, for LLM production.`}>
            <Checklist claims={claims} entries={llmChecklist} stage={s} />
          </Figure>
        )]),
      })}
      <Bibliography />
      <h2>Appendix A: The master process</h2>
      <p className="paper-todo">
        The master process as SPD2 draws it: each step in its job&rsquo;s lane, the products passed between steps named
        on the arcs. Image to add, as in the SPD source reports.
      </p>
    </>
  ),
};

/** The SNN paper's supporting reports, keyed by their ?doc= key. */
export const snnReports: Record<string, PaperConfig> = {
  'snn-data-coverage': centralReport,
  'snn-data-llm': llmReport,
};
