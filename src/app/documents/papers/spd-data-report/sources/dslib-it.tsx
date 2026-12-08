import { Cite, Figure } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';

/** DSLIB IT: the number of the sixteen projects each matched activity occurs in, from trace.json. */
const DSLIB_IT_REPEATS: [string, number][] = [
  ['Project management', 16], ['Coding', 15], ['Technical design', 13], ['Test execution', 12],
  ['Business analysis', 10], ['Bug fixing', 10], ['Test preparation', 9], ['Test coordination', 9],
  ['Validation and support', 8], ['Conceptual design', 8], ['Technical assembly test', 5], ['Requirements', 4],
  ['Deploy to production', 4], ['UAT support', 4], ['User interface design', 4], ['Integration (mapping)', 3],
  ['ISP design', 1], ['Regression testing', 1],
];

function RepeatsChart({ rows, of }: { rows: [string, number][]; of: number }) {
  const left = 56, col = 22, unit = 8, top = 16, base = top + of * unit;
  const width = left + rows.length * col + 8, height = base + 76;
  return (
    <svg viewBox={`0 0 ${width} ${height}`} style={{ width: '80%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <text x={left - 18} y={8} fontSize={7.5} fill="#999" fontStyle="italic">
        Projects the activity occurs in, of {of}
      </text>
      {Array.from({ length: of + 1 }, (_, i) => i).filter((i) => i % 2 === 0).map((i) => (
        <g key={i}>
          <line x1={left} x2={width - 8} y1={base - i * unit} y2={base - i * unit} stroke="#e6e4e0" strokeWidth={0.6} />
          <text x={left - 4} y={base - i * unit + 2.5} fontSize={7} fill="#999" textAnchor="end">{i}</text>
        </g>
      ))}
      {rows.map(([name, n], i) => {
        const x = left + i * col + col / 2;
        return (
          <g key={name}>
            <rect x={x - 8} y={base - n * unit} width={16} height={n * unit} fill="#9aa5b1" />
            <text x={x + 3} y={base + 8} fontSize={7.5} fill="#555" textAnchor="end" transform={`rotate(-45 ${x + 3} ${base + 8})`}>{name}</text>
          </g>
        );
      })}
    </svg>
  );
}

export const dslibIt: Source = {
    name: 'DSLIB IT', slug: 'DSLIB-IT', doc: 'spd-data-dslib-it', modes: ['plans', 'ran'],
    checklist: {
      ...built('16', 19),
      ...assigned('Agents are assigned to each step before the work.'),
      floors: none('Agents are identified within each project only.'),
      forecasting: { status: 'tested', error: 72, over: 0.13, ref: 81, na: ['from'], note: 'Wide; a reference class of every other project, unmatched, wider still.' },
      descriptors: { status: 'tested', error: 31, over: 0.13, from: 72, na: ['ref'], note: 'Each step’s planned cost and duration carry the gain, the forecasts a little wide; without the SAP build 38% and calibrated (0.21). No two projects select the same nodes, so no reference class matches on them.' },
      unimodal: none('Too few records per step.'),
      'descriptors-categorical': none('None recorded.'),
      materials: none('None recorded.'),
      dependent: none('Cost is hours times a rate, so depends on duration alone.'),
      'context-agent': none('Agents are identified within each project only.'),
      'context-hour': none('Dated by day.'),
      'exposure-level': none('Agents are identified within each project only.'),
      pooled: none('Agents are identified within each project only.'),
      transfer: none('One kind of project.'),
      contracts: { status: 'tested', note: 'Job totals a little narrow, 0.33 over at r = 0.8 on 45 jobs; from the eligible agents’ records the same, every employee qualified for every project.' },
      extension: none('Each project’s steps are fixed by its plan before the work.'),
      'extension-effects': none('Each project’s steps are fixed by its plan before the work.'),
      reissue: none('Each project’s steps are fixed by its plan before the work.'),
      reforecast: { status: 'partial', error: 9, over: 0.13, na: ['from', 'ref'], note: 'At the tracking periods, not step by step (every project’s steps overlap): the final duration with the dated plan, against earned schedule’s 16% at the first period, closer in 10 of 15, with hindsight of the other projects; no reference class forecast, no project matching another.' },
      downstream: none('Agents are identified within each project only.'),
      'progress-outputs': none('No products recorded.'),
      'progress-telemetry': none('None recorded.'),
      deviations: none('Too few overruns (2) to tell the flags apart.'),
      'job-whole': none('Within a project, 3 employees with three or more steps after their own and after another’s, too few.'),
      'context-spread': none('No context recorded.'),
      'context-apart': none('Agents are identified within each project only.'),
      merge: { status: 'not shown', error: 44, over: 0.19, from: 44, na: ['ref'], note: 'The 73 converging steps, paths sampled; without it, the critical path of medians, as close and about as often over (0.30 against 0.32, at the median).' },
      'sum-percentiles': { status: 'not shown', over: 0.13, na: ['error', 'from', 'ref'], note: 'Accumulated; the steps’ r = 0.8 values summed come 1.10 times larger, but as often over (0.13).' },
      'next-node': none('Too few projects.'),
      selfselect: none('Agents are assigned to each step before the work.'),
      thinning: { status: 'tested', error: 48, from: 31, na: ['ref'], note: 'With the descriptors, from 10 past projects, forecasting 30 of 32; without it, from all 15; the reference class forecast none.' },
      allocation: none('Agents are identified within each project only.'),
      selection: { status: 'partial', error: 31, over: 0.13, na: ['from', 'ref'], note: 'No reference class to match; against the plan scaled by past overruns, 39% against the model’s 33% with the planned cost, level project by project (8 of 15).' },
      'metric-kind': none('Both metrics are amounts.'),
      'context-tool': none('Not recorded.'),
      'context-material': none('Not recorded.'),
      'context-other': none('Started by tracking week only.'),
      'cold-start': { status: 'partial', error: 26, over: 0.31, from: 77, na: ['ref'], note: 'Across the steps, the plan mixed with one project’s records; without it, the records alone (0.46 over); the plan alone 26% (0.38): the mix as close as the plan and better calibrated, the records far behind to 10 projects.' },
      'along-paths': { status: 'tested', error: 31, over: 0.13, from: 36, na: ['ref'], note: 'Duration along the process; without it, the steps’ sum (0.13 over).' },
      correlated: { status: 'partial', error: 48, over: 0.31, from: 45, na: ['ref'], note: 'Job totals, steps as running together; without it, as unrelated (0.33 over), on 45 jobs.' },
      interaction: { status: 'not shown', na: ['error', 'over', 'from', 'ref'], note: 'No link between a project’s error and its distinct nodes (+0.11).' },
    },
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, its steps added as unrelated, gives totals a little narrow (0.33 over at{' '}
          <em>r</em> = 0.8, on 45 jobs).
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The process baseline, each step from its past records with neither descriptors nor context, is wide (72% on 15
          projects, 0.13 over at <em>r</em> = 0.8). The count of Component instances gains little on the whole project
          (58%): a Component&rsquo;s share of the work varies widely, and where a project brings none the fit
          reads that as no work, though it means the design was not split. Each step&rsquo;s planned cost, from the
          plan made before the work, takes the whole project to 33%, or 31% with the planned duration too (0.13 over,
          a little wide), level with the plan scaled by the other projects&rsquo; ratio of actual to planned (39%,
          closer on 8 of 15). The SAP build (C2015-26) swings the figures: unlike the client&rsquo;s other projects, it
          is itself forecast far off (149%), but its records bring the others closer, and without it the model is 38%
          and calibrated (0.21). These are on the duration accumulated along the master&rsquo;s paths, which moves
          with the arcs; on the total hours worked, which no arc touches, the model with the planned work is 35%
          (0.13). A reference class of every other project, as there is nothing to match on, is wider still (81%). In 26 of 137 steps
          every actual equals its plan, and those steps are forecast worse than the rest (105% against 59%), so the
          copied actuals do not flatter the results.
        </p>
        <p>
          Agents are assigned to each step before the work, so the team is known in advance. A step&rsquo;s hours
          forecast as the hours per agent times the team does better where the team does the work (Technical
          design 63% against 95%, Bug fixing 66% against 115%) and worse where it does not (Test execution 76% against
          62%); Coding is level (95% against 94%). Agents are identified within each project only, so no agent&rsquo;s record carries across projects,
          and no test of the agent can be made.
        </p>
        <p>
          Adding a job&rsquo;s steps as running long together does a little better than as unrelated (0.31 over at{' '}
          <em>r</em> = 0.8, against 0.33, on 45 jobs). Where several paths meet, at 73 steps, sampling each path is
          no better than the critical path of medians (44% each, over the median forecast 0.30 against 0.32).
        </p>
      </>
      ),
      Control: (
      <>
        <p>
          In the comparisons during progress the model has hindsight. The projects overlap, so the other
          projects&rsquo; final results, which it reads, were mostly not known at the time, where earned value and
          earned schedule read only the project so far.
        </p>
        <p>
          During progress, the final cost was forecast at each project&rsquo;s tracking periods and set against
          the earned value forecasts recorded with it. Both start from the cost spent so far: earned value adds the
          plan&rsquo;s remaining cost, scaled by the project&rsquo;s performance so far; the model adds a forecast of
          each step still to do, read from the other projects&rsquo; records. Earned value is the closer at the first two periods, 13% by the cost
          performance index against 28%, and 10% against 16%; the model is ahead at the third, 6% against 8% (15, 14
          and 9 projects). Over all the periods together (44 forecasts), the model&rsquo;s typical error is 18%, but
          it runs over its forecast at <em>r</em> = 0.8 in a third of them, too narrow. No matched reference class
          forecast can be made, as no two projects select the same nodes. With sixteen projects of one kind, the results are indicative
          only.
        </p>
        <p>
          The final duration was set against earned schedule at the same periods. Without the plan, earned schedule
          leads until the last period (16% against 50% at the first). Given the dated plan it extends, the remaining
          planned days scaled by each step&rsquo;s ratio of actual to planned duration, read from the other
          projects, the model leads at every period: 8.7%, 4.1%, 5.7%, 3.8% and 4.2% against 15.5%, 10.1%, 7.1%,
          8.8% and 8.0%, closer in 10 of 15 projects at the first, a little wide (0.13 over at <em>r</em> = 0.8).
          The gain is mostly the steps&rsquo;: one ratio pooled over every step gives earned schedule&rsquo;s own
          figures at the first two periods and 5.9% to 6.9% after, and step by step, which work remains and each one&rsquo;s own record, is closer on most projects.
        </p>
      </>
      ),
    },
    gaps: ['G1', 'G3', 'G4', 'G5', 'G6', 'G7', 'G8'],
    limits: ['L1', 'L2'],
    wanted: (
      <Figure table caption="Examples of key descriptors (G1) the schedules do not record, each known before a project starts, with the node it would be bound to and the steps it would inform.">
        <table>
          <thead>
            <tr><th>Descriptor</th><th>Kind</th><th>Node</th><th>Steps it would inform</th></tr>
          </thead>
          <tbody>
            <tr><td>Number of users</td><td>numerical</td><td>Delivered solution</td><td>Requirements, Test execution, Deploy to production</td></tr>
            <tr><td>Number of screens</td><td>numerical</td><td>User interface design</td><td>User interface design, Coding, Test preparation</td></tr>
            <tr><td>Number of systems it connects to</td><td>numerical</td><td>Integration mapping</td><td>Integration (mapping), Coding, Technical assembly test</td></tr>
            <tr><td>Records to migrate</td><td>numerical</td><td>Component</td><td>Coding, Test execution</td></tr>
            <tr><td>New system or change to an existing one</td><td>categorical</td><td>Delivered solution</td><td>Business analysis, Technical design, Regression testing</td></tr>
          </tbody>
        </table>
      </Figure>
    ),
    source: (
      <p>
        DSLIB v3.4 <Cite id="batselier2015" />, a library of real projects&rsquo; schedules, holds 31 IT projects,
        each a workbook of activities with planned and actual durations and costs, tracked over several periods.
        The source was chosen because it is built for project management research, records each activity&rsquo;s
        actual values against its plan, and carries the library&rsquo;s own earned value and earned schedule
        forecasts at each tracking period, so the model can be set against the established methods on the same
        projects.
      </p>
    ),
    preparation: (
      <>
        <p>
          Sixteen of the 31 projects were used (C2015-10 to 24 and C2015-26): they follow one organisation&rsquo;s
          template, so the same work carries similar names across them. C2015-17 and C2015-26, the SAP build, joined
          the fourteen first used once mapping the projects left out showed nearly all their work lands on a step.
          The other fifteen describe their work too differently for it to be matched with confidence, and how far
          they fit the master is tested in Appendix B. Minor variations in the activities&rsquo; names  across the projects used were  aligned, as
          listed in Appendix A.
        </p>
        <Figure caption="How often the matched activities recur across the sixteen projects used.">
          <RepeatsChart rows={DSLIB_IT_REPEATS} of={16} />
        </Figure>
        <p>
          Where a project splits an activity by the system it works on (&ldquo;design - dwh&rdquo;, &ldquo;design -
          hp&rdquo;), each was taken at the step for its kind of work, once for each system. Each activity gives one record at its step: its actual duration, in working hours at 8 hours a day, and its
          actual cost, both from the last tracking period. The duration is the activity&rsquo;s elapsed working time,
          from its start to its end, not the effort spent on it. It is attributed to the first employee assigned to it. An
          activity named more than once in a project gives several records at its step: 548 records in all,
          17 of them the kick-off&rsquo;s, the two activities with no actuals (C2015-19) giving none, and 167
          agents, one per employee per project.
        </p>
      </>
    ),
    authoring: {
      process: (
        <p>
          The master process was taken from the projects&rsquo; schedules (M3, as the coverage report labels
          it): 19 steps in 6 jobs, with duration and cost as metrics. The steps were taken as the schedules&rsquo;
          activities, matched across projects, not steps broken down as the paper sets out (the data fixed the
          granularity), with a Kick-off step added at the start of the Project management job, taking no time. Two of the steps
          occur in only one project. Jobs were inferred from the activity names, as no roles are recorded. Of the 64
          arcs, 19 are links the schedules record and 45 were reasoned. Left out were post go-live support, as
          aftercare, and three links that run against the order the other arcs give, such as validation to design
          in C2015-19, which would close a cycle in the master.
        </p>
      ),
      specification: (
        <p>
          The specification was inferred from the activities recorded: the Delivered solution and its parts, each
          system an instance of Component. Each step is brought by one node, bound to the planned cost and duration of its activities from the
          baseline schedule, a system&rsquo;s node to that system&rsquo;s; the solution is bound to the
          project&rsquo;s total planned cost and duration. Each project&rsquo;s selection was read back from the
          steps that ran (S1): 16 distinct selections, deriving 16 distinct processes.
        </p>
      ),
      choices: (
        <>
          <p>
            The arcs were reasoned from the projects&rsquo; template and how IT delivery depends (design before
            build, test what is built). Kick-off takes the Request and passes the Scope and plan to the work; the
            schedules&rsquo; two links from project management, to Conceptual design and Technical design, tie their
            dates to it and are kept as its own. Business analysis passes on in turn, and the design documents
            (Technical design, Integration (mapping), User interface design and ISP design) are each worked from it,
            not from one another. Test coordination&rsquo;s Test plan comes before Test preparation&rsquo;s Test
            cases, and Test execution runs the cases on the build. Defects found in Technical assembly test and Test
            execution pass to Bug fixing, and its Fixes to Regression testing, then to UAT support and Deploy to
            production.
          </p>
          <p>
            Project management was taken as level of effort, running alongside the work from Kick-off to the
            handover. It passes on no product the work is done from, so its Project direction leaves the process at
            the end. Validation and support is fed by Kick-off alone, as what it validates is not recorded.
          </p>
        </>
      ),
      records: (
        <p>
          In 12 of 16 projects a step begins before one the process puts ahead of it, in 42 of 283 pairs: 25 against the
          master&rsquo;s reasoning (19 against the order reasoned, 6 where a skipped step was bridged) and 17 against links the
          schedules record, mostly Test execution and Bug fixing overlapping and Business analysis running into the
          design steps; only 2 are within one Component. Only starts can be compared, as no delivery of a product is recorded, mostly one or two weeks
          apart. A recorded start may not be when the work began, and an early start may be work on early parts of its
          input, so the arcs are kept, as they reflect how the work depends, and the conflicts are reported as
          findings.
        </p>
      ),
    },
    scoring: (
      <p>
        Each project was forecast from the other fifteen&rsquo;s records, leave-one-out, as sixteen projects are too
        few to split in time; C2015-22 is not forecast, as one of its steps occurs in no other project. The model is
        set against the process baseline, the model with neither descriptors nor context, and each step against the
        plain median of its past records. The reference
        class forecast has nothing to match on, as no two projects select the same nodes, so the plan scaled by the
        other projects&rsquo; ratio of actual to planned stands in for it. A project&rsquo;s duration is accumulated
        along the master&rsquo;s paths, so it moves with the arcs; it is also scored as the total hours worked, the
        steps summed, which no arc touches. The typical error and calibration are as the coverage report defines them (its Section 3.3).
      </p>
    ),
    quality: (
      <>
        <ul>
          <li>
            <strong>Rated authentic.</strong> DSLIB&rsquo;s builders rate the plans and progress records of 19 of
            its 31 IT projects as authentic.
          </li>
          <li>
            <strong>Limited repetition.</strong> The projects name their activities in their own terms
            and break their work down at their own granularity and in their own structure, so there is limited repetition across projects.
          </li>
          <li>
            <strong>Part of the error is the reporting&rsquo;s.</strong> Some activities&rsquo; actuals equal their
            plans exactly, and hours bunch on tens (16%, against 10% by chance). Hours recalled or copied from the plan carry error of their own, which no forecast can
            remove.
          </li>
          <li>
            <strong>No context of time.</strong> Nine in ten activities start on a Monday, so the hour and the
            weekday cannot be read, nor which of two steps began first within a week.
          </li>
        </ul>
      </>
    ),
    appendix: (
      <>
        <h2>Appendix A: Activity synonyms</h2>
        <p>Each step, and the activity names matched to it.</p>
        <ul>
          <li><strong>Business analysis:</strong> analysis - business analysis, analysis - functioneel, analysis - support by code &amp; test, analyse, analyse aia.</li>
          <li><strong>Conceptual design:</strong> analysis - solution concept.</li>
          <li><strong>Technical design:</strong> design - technical design, design - cdm/process design.</li>
          <li><strong>User interface design:</strong> design - user interface design, design - sad/interface design, design front.</li>
          <li><strong>Integration mapping:</strong> design mapping.</li>
          <li><strong>Coding:</strong> development - coding, development - build isp.</li>
          <li><strong>Technical assembly test:</strong> development - technical assembly (test), development - tat testing, build - technical assembly test.</li>
          <li><strong>Bug fixing:</strong> development - bugfixing (and support), build - bugfixing, test ict - build bugfixing, ipad: fixing blocking issues.</li>
          <li><strong>Test preparation:</strong> test ict - test preparation, test ict - distributiekanaal - prep.</li>
          <li><strong>Test coordination:</strong> test ict - test coordination, test ict - test support.</li>
          <li><strong>Test execution:</strong> test ict - test execution, test ict - test uitvoering, ict test.</li>
          <li><strong>UAT support:</strong> uat - test support, uat - test execution support.</li>
          <li><strong>Deploy to production:</strong> implementation - put in production, implementation - preparation, execution.</li>
        </ul>
        <p>
          Activities split by system are taken at technical design, coding or test execution, once for each
          system: AIA, data, DMS, DWH, ESB, extra fields, HP, iPad, ISP, MF, OMS, personal page, progress,
          distribution channel, stored procedures and TGL.
        </p>
        <h2>Appendix B: The projects left out</h2>
        <p>
          The seventeen IT projects first left out were mapped onto the master afterwards, to see how far the same
          steps recur. Each activity was taken as an existing step, a new step where the work has none, or not placed
          where its name does not say what work it is, every judgement recorded, the master unchanged. The SAP
          implementation was declared beforehand as not expected to fit. By their phases nearly all the work of
          C2015-17 and the SAP implementation (C2015-26) lands on a step, so both joined the projects used; the
          fifteen still left out are below.
        </p>
        <Figure table caption="The fifteen projects left out, mapped onto the master: activities, with their share of the project's activities and of its planned cost (three projects plan no cost).">
          <table>
            <thead>
              <tr><th>Project</th><th>Activities</th><th>Existing step</th><th>New step</th><th>Not placed</th></tr>
            </thead>
            <tbody>
              <tr><td>C2011-05</td><td>21</td><td>4 (19%, 5%)</td><td>14 (67%, 94%)</td><td>3 (14%, 1%)</td></tr>
              <tr><td>C2011-07</td><td>49</td><td>22 (45%, 25%)</td><td>23 (47%, 74%)</td><td>4 (8%, 1%)</td></tr>
              <tr><td>C2011-09</td><td>41</td><td>30 (73%, 28%)</td><td>11 (27%, 72%)</td><td>0</td></tr>
              <tr><td>C2012-01</td><td>21</td><td>11 (52%, 80%)</td><td>0</td><td>10 (48%, 20%)</td></tr>
              <tr><td>C2012-09</td><td>265</td><td>265 (100%, 100%)</td><td>0</td><td>0</td></tr>
              <tr><td>C2015-28</td><td>20</td><td>19 (95%, 96%)</td><td>1 (5%, 4%)</td><td>0</td></tr>
              <tr><td>C2016-08</td><td>99</td><td>86 (87%, 91%)</td><td>13 (13%, 9%)</td><td>0</td></tr>
              <tr><td>C2016-09</td><td>113</td><td>96 (85%, 86%)</td><td>16 (14%, 13%)</td><td>1 (1%, 1%)</td></tr>
              <tr><td>C2016-43</td><td>49</td><td>24 (49%, &ndash;)</td><td>19 (39%, &ndash;)</td><td>6 (12%, &ndash;)</td></tr>
              <tr><td>C2018-01</td><td>22</td><td>13 (59%, &ndash;)</td><td>1 (5%, &ndash;)</td><td>8 (36%, &ndash;)</td></tr>
              <tr><td>C2018-07</td><td>10</td><td>7 (70%, 81%)</td><td>3 (30%, 19%)</td><td>0</td></tr>
              <tr><td>C2023-02</td><td>55</td><td>28 (51%, 33%)</td><td>21 (38%, 55%)</td><td>6 (11%, 12%)</td></tr>
              <tr><td>C2023-03</td><td>76</td><td>55 (72%, &ndash;)</td><td>15 (20%, &ndash;)</td><td>6 (8%, &ndash;)</td></tr>
              <tr><td>C2023-05</td><td>63</td><td>4 (6%, 6%)</td><td>37 (59%, 46%)</td><td>22 (35%, 48%)</td></tr>
              <tr><td>C2024-03</td><td>143</td><td>97 (68%, 49%)</td><td>35 (24%, 46%)</td><td>11 (8%, 5%)</td></tr>
            </tbody>
          </table>
        </Figure>
        <p>
          About two thirds of the work lands on an existing step: the median project 68% of its activities and 64% of
          its planned cost. Most of the new work is installing and running systems (infrastructure, hardware,
          training, procurement and data migration), which the client&rsquo;s software projects did not do.
        </p>
      </>
    ),
    contexts: { tool: none('Not recorded.'), material: none('Not recorded.') },
};
