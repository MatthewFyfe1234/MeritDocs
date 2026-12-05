import { Bibliography, Cite, Figure, type PaperConfig } from '@/components/paper';
import references from '../references.json';
import { Legend, Summary, toneStyle } from './checklist';
import { GAPS, makeReport } from './dataset';
import type { Source } from './sources/helpers';
import { dslibIt } from './sources/dslib-it';
import { dslibConstruction } from './sources/dslib-construction';
import { machineShop } from './sources/machine-shop';
import { moodle } from './sources/moodle';
import {
  blueprintProofs, bpic2012, courts, generic, hot, lade, mimic, msha, sfBuildings, tablets, wahis,
} from './sources/to-follow';

/**
 * Supporting reports for the SPD paper: one per data source, each in the same fixed format (./dataset.tsx),
 * checked against the same tests (./checklist.tsx), and a central report combining their checklists.
 * Each source's report is in ./sources; its `doc` is its key in App.tsx's documents record.
 */

// In SPD2's order and with its names, so a dataset reads the same in the app, the home page and the reports.
const sources: Source[] = [
  generic, dslibIt, dslibConstruction, mimic, moodle, bpic2012, courts, sfBuildings, msha, hot, wahis, lade,
  machineShop, tablets, blueprintProofs,
];

/** A source whose report is still to follow, in the central report's table. */
const toFollow = toneStyle.red;
const nowrap = { whiteSpace: 'nowrap' } as const;
/** A cell with no figure, n/a or not yet run, in grey as in the checklists. */
const absent = { color: '#aaa' } as const;

const centralReport: PaperConfig = {
  title: 'SPD data reports: coverage',
  authors: ['Matthew Fyfe'],
  date: 'November 2026',
  numbered: true,
  citationStyle: 'numeric',
  exportFilename: 'Merit-SPD-Data-Coverage.pdf',
  references,
  content: (
    <>
      <h2>Introduction</h2>
      <p>
        This report summarises the evidence in support of the claims of the SPD paper, drawn from real records in fourteen
        sources, across eleven domains. The sources were chosen to show the model applied across both production (making something new)
        and remediation (bringing something that exists to a desired state). In every domain, work is specified
        and carried out in steps, by agents with tools and materials. Each source contains a limited reflection
        of this, and no single source includes everything needed to evaluate the model in full.
      </p>
      <p>
        Section 2 describes the data and what it lacks, and Section 3 how each source&rsquo;s master was authored
        and its forecasts scored. Section 4 gives the findings across the sources, and Section 5 the limits of the
        tests. Each source has a report of its own, giving its data, how its master was authored, its checklist and
        what it shows.
      </p>

      <h2>The data</h2>
      <Figure table caption="The sources at a glance. Master process and selection: the ways set out in Sections 3.1 and 3.2. Red: report to follow (preliminary results LLM-generated and unverified).">
      <table>
        <thead>
          <tr>
            <th>Source</th><th>Domain</th><th>Kind</th><th>Projects</th><th>Steps</th><th>Agents</th><th>Master process</th>
            <th>Selection</th><th>Tested by</th>
          </tr>
        </thead>
        <tbody>
          <tr><td style={nowrap}>DSLIB IT* <Cite id="batselier2015" /></td><td>IT projects</td><td>production</td><td>14</td><td>18</td><td>126</td><td>M3</td><td>S2</td><td>leave-one-out</td></tr>
          <tr><td style={nowrap}>DSLIB construction* <Cite id="batselier2015" /></td><td>house building</td><td>production</td><td>16</td><td>36</td><td>none recorded</td><td>M3</td><td>S2</td><td>leave-one-out</td></tr>
          <tr style={toFollow}><td style={nowrap}>MIMIC-IV <Cite id={['johnson2024mimic', 'johnson2023mimic']} /></td><td>hospital care</td><td>remediation</td><td>10,000</td><td>130</td><td>3,336</td><td>M2</td><td>S2</td><td>leave-one-out</td></tr>
          <tr><td>Moodle (TAWOS) <Cite id="tawosi2022" /></td><td>software issues</td><td>remediation</td><td>16,400</td><td>4</td><td>236</td><td>M1, M4</td><td>S2</td><td>half-yearly</td></tr>
          <tr style={toFollow}><td>Loans (BPIC 2012) <Cite id="vandongen2012" /></td><td>loan processing</td><td>remediation</td><td>9,606</td><td>5</td><td>56</td><td>M1, M4</td><td>S2</td><td>monthly</td></tr>
          <tr style={toFollow}><td>Courts (SCALES) <Cite id="schwartz2024" /></td><td>federal civil cases</td><td>remediation</td><td>14,958</td><td>10</td><td>5,935</td><td>M2, M4</td><td>S2</td><td>half-yearly</td></tr>
          <tr style={toFollow}><td>SF buildings (DBI) <Cite id="datasf-permits" /></td><td>building permits</td><td>production</td><td>27,874</td><td>6</td><td>3,730</td><td>M2</td><td>S2</td><td>quarterly</td></tr>
          <tr><td>Machine shop (Levy) <Cite id="levy2014" /></td><td>batch manufacturing</td><td>production</td><td>225</td><td>10</td><td>49</td><td>M4</td><td>S2</td><td>leave-one-out</td></tr>
          <tr style={toFollow}><td style={nowrap}>Tablets <Cite id="zagar2022" /></td><td>pharmaceutical manufacturing</td><td>production</td><td>936</td><td>2</td><td>none recorded</td><td>M2</td><td>S1</td><td>quarterly</td></tr>
          <tr style={toFollow}><td style={nowrap}>Mines (MSHA) <Cite id="msha-data" /></td><td>mine safety</td><td>remediation</td><td>36,709</td><td>4</td><td>9,474</td><td>M2</td><td>S3</td><td>quarterly</td></tr>
          <tr style={toFollow}><td style={nowrap}>Mapping (HOT) <Cite id="hot-tasking" /></td><td>mapping</td><td>production</td><td>2,486</td><td>2</td><td>1,063</td><td>M1</td><td>S1</td><td>weekly</td></tr>
          <tr style={toFollow}><td>Outbreaks (WAHIS) <Cite id="woah-wahis" /></td><td>outbreak response</td><td>remediation</td><td>10,756</td><td>13</td><td>90</td><td>M2</td><td>S2</td><td>half-yearly</td></tr>
          <tr style={toFollow}><td style={nowrap}>Pickups (LaDe) <Cite id="wu2023lade" /></td><td>parcel pickup</td><td>remediation</td><td>31,391</td><td>1</td><td>162</td><td>M1</td><td>S1</td><td>monthly</td></tr>
          <tr style={toFollow}><td style={nowrap}>Blueprint proofs <Cite id="etp-blueprints" /></td><td>mathematical formalisation</td><td>production</td><td>467</td><td>4</td><td>93</td><td>M1</td><td>S2</td><td>monthly</td></tr>
        </tbody>
      </table>
      </Figure>
      <p>
        * DSLIB IT and DSLIB construction are the IT and construction projects of DSLIB used here, a subset of
        each, as their reports explain.
      </p>
      <p>
        Each cut was fixed before any forecast was run on it, and none was chosen by how well it forecasts. In some
        sources the data was cut to keep only work that repeats. No value was filled in or estimated: names were
        matched or grouped, units converted, and timings and attributions derived from recorded values by stated
        rules, as each source&rsquo;s report sets out. Time is forecast as each source records it: elapsed time in
        most, work in the machine shop, and work, waiting and elapsed time apart in Moodle, the loans and the mapping;
        the mines add inspection hours to elapsed days. Each report states which, and what it assumes.
      </p>
      <h3>What the sources do not record</h3>
      <p>
        Each source lacks some of what the model would use. The gaps are coded here for the sources&rsquo; reports
        to cite; each report also gives examples of the descriptors it lacks.
      </p>
      <ul>
        {(Object.entries(GAPS) as [string, readonly [string, string]][]).map(([id, [name, text]]) => (
          <li key={id}><strong>{id}, {name}.</strong> {text}</li>
        ))}
      </ul>

      <h2>Method</h2>
      <h3>Authoring the master</h3>
      <p>
        Each source was translated into the model&rsquo;s objects as the paper
        defines them, its master process inferred from what the source records, in one or more of four ways:
      </p>
      <ul>
        <li>
          <strong>M1, the source&rsquo;s workflow.</strong> The steps are those the system the data comes from defines: a
          tracker&rsquo;s statuses, a workflow&rsquo;s work items, a task mapped then validated.
        </li>
        <li>
          <strong>M2, rules or a reference model.</strong> The steps and their order are reasoned from the rules the work
          follows (civil procedure, a citation&rsquo;s course, control measures, inspection stages) or from a model
          of the domain, and the records fitted to them.
        </li>
        <li>
          <strong>M3, the projects&rsquo; schedules.</strong> The steps and arcs are the activities and links of the
          projects&rsquo; own schedules.
        </li>
        <li>
          <strong>M4, the observed order.</strong> The arcs are the moves between steps that the projects make, as process
          mining derives them.
        </li>
      </ul>
      <p>
        Where a source left gaps, such as arcs between steps, they were added, reasoned from the domain, so that
        products pass from each step to what the project delivers, as the paper&rsquo;s authoring conventions intend;
        each derived process is then well formed.
      </p>
      <p>
        For each source, the nodes and structure of the master specification were inferred from what each step
        implicitly works on: the parts of what is made, or what is remediated and what it needs or is found to need.
        The nodes are bound with what is known of a project before it runs as descriptors.
      </p>
      <h3>Selections</h3>
      <p>
        A project&rsquo;s selection is inferred in one of three ways:
      </p>
      <ul>
        <li><strong>S1, fixed.</strong> Every project selects the same nodes.</li>
        <li><strong>S2, read back.</strong> The selection is read from the steps that ran.</li>
        <li>
          <strong>S3, extended by findings.</strong> Steps are added as findings are made, as an inspection&rsquo;s
          citations add theirs.
        </li>
      </ul>

      <h3>Forecasting</h3>
      <p>
        The model forecasts each step from its past records, drawing on the project&rsquo;s descriptors and the
        step&rsquo;s context, and accumulates the steps along the project&rsquo;s process by Monte Carlo sampling,
        10,000 draws. It is compared with two
        other forecasts, on the same projects:
      </p>
      <ul>
        <li>
          <strong>The process baseline.</strong> The model with neither descriptors nor context. Each descriptor and
          context is added to it alone, to show what it adds.
        </li>
        <li>
          <strong>The reference class forecast.</strong> The whole project forecast at once from past
          projects&rsquo; totals, matched on the same categorical values, descriptors and nodes, and scaled by a fit
          on the numerical descriptors and the count of each node. It knows what the model knows except the steps,
          so against it the model shows what forecasting by steps adds. Where a project has one step, it is the
          model.
        </li>
      </ul>
      <p>
        Only what is known before a project runs is fair to forecast from at its start, as a contract&rsquo;s
        forecast is. A selection read back from the steps that ran states what the project became, so a forecast
        from it knows the project&rsquo;s course in advance, for the model and the reference class forecast alike.
      </p>
      <p>
        Each step&rsquo;s forecast is a fit over the matching records, and the paper&rsquo;s structure leaves its
        form open: the implementation here is linear on the values recorded, with no further statistical
        refinement. Standard techniques can take its place without changing the model. They include fitting on the
        logarithm, scaling by a plan&rsquo;s ratio, regularising the fit, robust fitting, weighting past projects
        by similarity, pooling across projects or across steps of the same kind, bagging, calibrating the spread
        on past forecasts, and tuning the steps&rsquo; fits to the project&rsquo;s error.{' '}
        Section 4.2 sets some of them against this implementation in each source.
      </p>

      <h3>Scoring the forecasts</h3>
      <p>
        Forecasts are tested forward in time where the dates are real, each block of projects forecast
        from the records dated before it, and leave-one-out where they are not or the projects are too few. The
        typical error is the median of the absolute difference between the actual value and the forecast at
        <em> r</em> = 0.5, as a share of the forecast.
      </p>
      <p>
        Calibration is reported at <em>r</em> = 0.8 throughout, the P80 common in schedule risk analysis and in
        setting contingency, so that sources compare; each source&rsquo;s results also give <em>r</em> = 0.5 and 0.9.
        A forecast is calibrated where the share of projects over it is within chance of 1 &minus; <em>r</em>, 0.20
        at <em>r</em> = 0.8.
      </p>
      <p>
        Where a technique gains less in one source than another, two reasons are kept apart where they can be: what the
        source records, as shifted dates hide the weekday, and what is specific to the domain, as staff arriving
        trained flatten the learning curve.
      </p>

      <h2>Findings</h2>
      <p>
        Each claim is marked by the most any verified source shows, with the sources that show it in full or in part.
        Each source&rsquo;s report carries the same table, marked for that source, with its figures.
      </p>
      <Legend preliminary />
      <h3>Plan</h3>
      <Figure table breakable caption="The claims at Plan.">
        <Summary datasets={sources} stage="Plan" />
      </Figure>
      <p>
        Every source was translated into the model&rsquo;s objects, each project&rsquo;s
        selection deriving the steps recorded for it, from one distinct process in a source to 172; since the
        specifications are built from the records, this shows the objects hold the data, not that a specification
        written beforehand selects the right process.
      </p>
      <h3>Forecasting &amp; risk</h3>
      <Figure table breakable caption="The claims at Forecasting & risk.">
        <Summary datasets={sources} stage="Forecasting & risk" />
      </Figure>
      <p>
        The forecasts are calibrated within chance leave-one-out in MIMIC-IV, DSLIB construction, the machine shop and DSLIB
        IT, and forward in time in the pickups, the tablets and the mines&rsquo; days; the mines&rsquo; hours run
        cautious. Forward in time, the past holds only the projects already ended, so the long ones are missing from
        it and the rest run over, a little in Moodle and the loans, much in the courts, the outbreaks, SF buildings
        and the mapping, the reference class forecast as far off or further; leave-one-out, each is near calibrated.
        The steps learn also from the finished steps of projects still running: learning only from finished
        projects, as the reference class forecast must, would take SF buildings from 104% to 135% and the mines from
        0.25 to 0.31 over at <em>r</em> = 0.8. Descriptors help where they drive the work (the tablets&rsquo; Production 3% against the plain median&rsquo;s 53%,
        the machine shop&rsquo;s Round grinding 44% against 70%, MIMIC-IV&rsquo;s Bedside care and samples 47% against 77%, by case type)
        and hurt where they do not, as the loans&rsquo; amount. In MIMIC-IV the nodes selected add nothing beyond
        the case type (62% each). Steps in fewer than five projects forecast
        erratically, sometimes exactly and sometimes several times off: 6 of 14 are off by more than 100%, against 1 of
        13 in five to nine; nearly all are DSLIB&rsquo;s.
      </p>
      <p>
        Context alone helps where it bears on the work or stands for it, scored at the step it applies to, once
        the step is ready: MIMIC-IV&rsquo;s hour takes the neurologist&rsquo;s Discharge or transfer to 53%,
        against 91% for its placebo, Moodle&rsquo;s
        weekday its Testing from 80% to 55% and the loans&rsquo; hour their leads to 82%, against 93% for its
        placebos. The last two hold within each agent&rsquo;s own records, so are the time&rsquo;s, not who
        works then. Elsewhere the hour and the season differ within an agent&rsquo;s records, but too little to
        sharpen the forecast. Added to the descriptors, a context mostly adds nothing, as agents follow the case;
        the mines&rsquo; offices (41% to 38% in hours) add only alongside them, and the courts&rsquo; judges,
        assigned at random, nothing. The machine shop&rsquo;s contexts are still to be scored at the step. Criteria on performance admit agents who overrun less in eight of the nine sources that test them.
      </p>
      <Figure table caption={<>Standard techniques set against the model as built, each declared before it ran: the typical error on the whole project, each source&rsquo;s arms on the same projects (DSLIB IT duration and DSLIB construction cost, leave-one-out; the machine shop hours, leave-one-out; Moodle turnaround, forward in time). ¹ With ratio scaling. ² With ratio scaling and the plan. n/a: the technique cannot apply (no plan recorded, or no order in time); –: not yet run. Both in grey.</>}>
        <table>
          <thead>
            <tr><th>Technique</th><th>DSLIB IT</th><th>DSLIB construction</th><th>Machine shop</th><th>Moodle</th></tr>
          </thead>
          <tbody>
            <tr><td>As built</td><td>29%</td><td>5%</td><td>33%</td><td>60%</td></tr>
            <tr><td>Ratio scaling</td><td>27%</td><td>6%</td><td>33%</td><td style={absent}>–</td></tr>
            <tr><td>Plan mixed in</td><td>29%</td><td>4%</td><td style={absent}>n/a</td><td style={absent}>n/a</td></tr>
            <tr><td>Ratio scaling with the plan</td><td><strong>20%</strong></td><td>4%</td><td style={absent}>n/a</td><td style={absent}>n/a</td></tr>
            <tr><td>Robust fit</td><td>28%¹</td><td>5%¹</td><td>32%</td><td style={absent}>–</td></tr>
            <tr><td>Log fit</td><td>32%²</td><td>4%²</td><td style={absent}>–</td><td style={absent}>–</td></tr>
            <tr><td>Ridge</td><td>28%</td><td>6%</td><td>33%</td><td style={absent}>–</td></tr>
            <tr><td>Bagging</td><td><strong>20%</strong></td><td>6%</td><td><strong>32%</strong></td><td style={absent}>–</td></tr>
            <tr><td>Steps run together</td><td>29%</td><td>5%</td><td><strong>32%</strong></td><td>60%</td></tr>
            <tr><td>Recency weighting</td><td style={absent}>n/a</td><td style={absent}>n/a</td><td style={absent}>n/a</td><td>59%</td></tr>
            <tr><td>Spread widened</td><td>38%</td><td>5%</td><td>33%</td><td>60%</td></tr>
            <tr><td>Pooled with everyone&rsquo;s</td><td>46%</td><td>10%</td><td>35%</td><td>60%</td></tr>
            <tr><td>The plan, scaled by past overruns</td><td>32%</td><td><strong>2%</strong></td><td style={absent}>n/a</td><td style={absent}>n/a</td></tr>
            <tr><td>Best against as built</td><td>closer on 8, further on 5 (p 0.58)</td><td>closer on 12, further on 4 (p 0.08)</td><td style={absent}>–</td><td style={absent}>–</td></tr>
          </tbody>
        </table>
      </Figure>
      <p>
        The standard techniques add little to the model as built, a point or two either way, except where a plan
        carries what the records lack: DSLIB construction&rsquo;s plan, scaled by past overruns, beats every variant, and on
        DSLIB IT the plan mixed in with ratio scaling takes the error from 29% to 20%, which thirteen projects cannot
        tell from chance. Pooling with everyone&rsquo;s records hurts where projects are few and unlike, DSLIB IT
        29% to 46%.
      </p>
      <h3>Control</h3>
      <Figure table breakable caption="The claims at Control.">
        <Summary datasets={sources} stage="Control" />
      </Figure>
      <p>
        Forecasts updated as steps complete beat the whole project&rsquo;s given the time or cost so far in eight of
        nine sources, in some only late, the machine shop most (32% against 53% after one step, closer in 82
        projects against 32).
        Against earned value, the model is level on DSLIB construction and holds mid-way, where the cost performance index
        carries early overruns forward; on DSLIB IT, forecast from thirteen unlike projects, it is behind at the first
        period (21% against 13%) and level after. Telemetry sharpens the forecast where it counts toward a known end, as the tablet
        press&rsquo;s output against the batch size, and deviations read across a project foreshadow its overrun
        better than a single step&rsquo;s.
      </p>

      <h2>Limits</h2>
      <p>How the tests were run limits what they show.</p>
      <ul>
        <li>
          <strong>Confounding.</strong> Contexts follow the case, as where one nurse handles most of one kind of
          case, so their effects are associations, told apart only where assignment is random, as of the
          courts&rsquo; judges.
        </li>
        <li>
          <strong>Round values.</strong> In many sources values bunch on round numbers, so part of the error is the
          recording&rsquo;s, which no forecast can remove.
        </li>
        <li>
          <strong>Contexts&rsquo; cut points.</strong> Thirds, load and time elapsed are set from all the data, a
          small leak.
        </li>
        <li>
          <strong>Running projects.</strong> In a fold&rsquo;s past they carry their final selection, nodes added
          later included.
        </li>
        <li>
          <strong>Short windows.</strong> Forward folds learn only from projects already ended, so long-running
          projects run long against both forecasts.
        </li>
        <li>
          <strong>Agent labels.</strong> A record with several agents is labelled by the alphabetically first.
        </li>
      </ul>
      <Bibliography />
    </>
  ),
};

/** Every report, keyed as App.tsx's documents record keys them: the central report and one per source. */
export const spdDataReports: Record<string, PaperConfig> = {
  'spd-data-coverage': centralReport,
  ...Object.fromEntries(sources.map(s => [s.doc, makeReport(s)])),
};
