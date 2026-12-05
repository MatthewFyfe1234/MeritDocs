import { Cite, Figure } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';

/** DSLIB IT: the number of the fourteen projects each matched activity occurs in, from trace.json. */
const DSLIB_IT_REPEATS: [string, number][] = [
  ['Project management', 14], ['Coding', 13], ['Technical design', 11], ['Test execution', 10],
  ['Business analysis', 8], ['Bug fixing', 8], ['Test preparation', 8], ['Validation and support', 7],
  ['Test coordination', 7], ['Conceptual design', 6], ['Requirements', 4], ['Technical assembly test', 4],
  ['Deploy to production', 3], ['UAT support', 3], ['User interface design', 3], ['Integration (mapping)', 2],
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
      ...built('14', 18),
      ...assigned('Agents are assigned to each step before the work.'),
      floors: none('Agents are identified within each project only.'),
      forecasting: { status: 'tested', error: 61, over: 0.23, ref: 85, na: ['from'], note: 'Wide; 3 of 13 over, within chance.' },
      descriptors: { status: 'tested', error: 29, over: 0.23, from: 61, na: ['ref'], note: 'Each step’s planned cost carries the gain; no two projects select the same nodes, so no reference class matches on them.' },
      unimodal: none('Too few records per step.'),
      'descriptors-categorical': none('None recorded.'),
      materials: none('None recorded.'),
      dependent: none('Cost is hours times a rate, so depends on duration alone.'),
      'context-agent': none('Agents are identified within each project only.'),
      'context-hour': none('Dated by day.'),
      'exposure-level': none('Agents are identified within each project only.'),
      pooled: none('Agents are identified within each project only.'),
      transfer: none('One kind of project.'),
      contracts: { status: 'tested', note: 'Job totals a little narrow, 0.28 over at r = 0.8.' },
      extension: none('Each project’s steps are fixed by its plan before the work.'),
      'extension-effects': none('Each project’s steps are fixed by its plan before the work.'),
      reissue: { status: 'partial', note: 'Re-issued contracts nearer calibration, on few jobs.' },
      reforecast: none('No checkpoints step by step, every project’s steps overlapping.'),
      downstream: none('Agents are identified within each project only.'),
      'progress-outputs': none('No products recorded.'),
      'progress-telemetry': none('None recorded.'),
      deviations: none('Too few projects.'),
      'job-whole': none('Agents are identified within each project only.'),
      'context-spread': none('No context recorded.'),
      'context-apart': none('Agents are identified within each project only.'),
      merge: { status: 'partial', error: 46, over: 0.24, from: 47, na: ['ref'], note: 'Converging steps, paths sampled; without it, the critical path of medians (0.42 over).' },
      'sum-percentiles': { status: 'tested', over: 0.31, na: ['error', 'from', 'ref'], note: 'Accumulated; the steps’ r = 0.8 values summed come 1.17 times larger (0.23 over).' },
      'next-node': none('Too few projects.'),
      selfselect: none('Agents are assigned to each step before the work.'),
      thinning: { status: 'tested', error: 25, from: 29, na: ['ref'], note: 'From 10 past projects, forecasting 24 of 28; without it, from all 13; the reference class forecast none.' },
      selection: { status: 'partial', error: 29, na: ['from', 'ref'], note: 'No reference class to match; against the plan scaled by past overruns, 32%, not clear project by project.' },
      'metric-kind': none('Both metrics are amounts.'),
      'context-tool': none('Not recorded.'),
      'context-material': none('Not recorded.'),
      'context-other': none('Started by tracking week only.'),
      'cold-start': { status: 'not shown', error: 40, over: 0.24, from: 70, na: ['ref'], note: 'Across the steps, the plan mixed with one project’s records; without it, the records alone; the plan alone 40% (0.31) beats the records from 1 to 10 projects, the mix no closer, though better calibrated.' },
      'along-paths': { status: 'tested', error: 29, over: 0.23, from: 53, na: ['ref'], note: 'Duration along the process; without it, the steps’ sum (0.15 over).' },
      correlated: { status: 'partial', error: 47, over: 0.25, from: 46, na: ['ref'], note: 'Job totals, steps as running together; without it, as unrelated (0.28 over).' },
      interaction: { status: 'not shown', na: ['error', 'over', 'from', 'ref'], note: 'No link between a project’s error and its distinct nodes (+0.05).' },
    },
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, its steps added as unrelated, gives totals a little narrow (0.28 over at{' '}
          <em>r</em> = 0.8, on 36 jobs).
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The process baseline, each step from its past records with neither descriptors nor context, is wide (61% on 13
          projects, 3 of them over at <em>r</em> = 0.8, against 2.6 expected). The count of Component instances gains little on the whole project
          (63%, 0.23): a Component&rsquo;s share of the work varies widely, and where a project brings none the fit
          reads that as no work, though it means the design was not split. Each step&rsquo;s planned cost, from the
          plan made before the work, takes the whole project to 27% (0.31), or 29%
          with the planned duration too (0.23), level with the plan scaled by the other projects&rsquo; ratio of
          actual to planned (32%). These are on the duration accumulated along the master&rsquo;s paths, which moves
          with the arcs; on the total hours worked, which no arc touches, the model with the planned work is 43%
          (0.31), on 13 projects. The reference class forecast, with nothing to match on, is wider still (85%). In 19
          of 113 steps every actual equals its plan, and those steps are forecast no better than the rest.
        </p>
        <p>
          Agents are assigned to each step before the work, so the team is known in advance. A step&rsquo;s hours
          forecast as the hours per agent times the team does better where the team does the work (Technical
          design 58% against 98%, Coding 69% against 77%) and worse where it does not (Project management 57% against
          39%). Agents are identified within each project only, so no agent&rsquo;s record carries across projects,
          and no test of the agent can be made.
        </p>
        <p>
          Adding a job&rsquo;s steps as running long together does a little better than as unrelated (0.25 over at{' '}
          <em>r</em> = 0.8, against 0.28). Where several
          paths meet, sampling each path is as close as the critical path of medians (46% against 47%) and better
          calibrated (0.24 against 0.42 over at <em>r</em> = 0.8).
        </p>
      </>
      ),
      Control: (
      <>
        <p>
          Where a job&rsquo;s steps grow after it has begun, as read from when each step&rsquo;s
          work started, its contract re-issued from the grown selection runs over 30% of the time at <em>r</em> =
          0.8, against 59% for the contract offered when the job began, on 27 jobs.
        </p>
        <p>
          During progress, the final cost was forecast at each project&rsquo;s tracking periods and set against
          the earned value forecasts recorded with it. Both start from the cost spent so far: earned value adds the
          plan&rsquo;s remaining cost, scaled by the project&rsquo;s performance so far; the model adds a forecast of
          each step still to do, read from the other projects&rsquo; records. Earned value is the closer at the first period, 13% by the cost
          performance index against 21%; the two are level after, 15% against 18% at the second and 9% against 8% at
          the third (13, 12 and 7 projects). Over all the periods together (36 forecasts), the model&rsquo;s typical
          error is 19%, but it runs over its forecast at <em>r</em> = 0.8 in half of them, too narrow. No reference
          class forecast can be made, as no project matches another. With
          fourteen projects of one kind, the results are indicative only.
        </p>
      </>
      ),
    },
    gaps: ['G1', 'G3', 'G4', 'G5', 'G6', 'G7', 'G8'],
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
        each a workbook of activities with planned and actual durations and costs. The source was chosen because it
    is built for project management research and records each activity&rsquo;s actual values against its plan.
      </p>
    ),
    preparation: (
      <>
        <p>
          Fourteen of the 31 projects were used (C2015-10 to 16 and 18 to 24): they follow one organisation&rsquo;s
          template, so the same work carries similar names across them; the other seventeen describe their work too differently for it to be
          matched with confidence, and how far they fit the master is tested in Appendix B. Minor variations in the activities&rsquo; names  across the projects used were  aligned, as
          listed in Appendix A.
        </p>
        <Figure caption="How often the matched activities recur across the fourteen projects used.">
          <RepeatsChart rows={DSLIB_IT_REPEATS} of={14} />
        </Figure>
        <p>
          Where a project splits an activity by the system it works on (&ldquo;design - dwh&rdquo;, &ldquo;design -
          hp&rdquo;), each was taken at the step for its kind of work, once for each system. Each activity gives one record at its step: its actual duration, in working hours at 8 hours a day, and its
          actual cost, both from the last tracking period. The duration is the activity&rsquo;s elapsed working time,
          from its start to its end, not the effort spent on it. It is attributed to the first employee assigned to it. An
          activity named more than once in a project gives several records at its step: 504 records in all,
          28 of them the kick-off&rsquo;s, the two activities with no actuals (C2015-19) giving none, and 126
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
          occur in only one project. Jobs were inferred from the activity names, as no roles are recorded. Of the 60
          arcs, 13 are links the schedules record and 47 were reasoned. Left out were post go-live support, as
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
          steps that ran (S2): 14 distinct selections, deriving 14 distinct processes.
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
          In 10 of 14 projects a step begins before one the process puts ahead of it, in 31 of 195 pairs: 24 against the
          master&rsquo;s reasoning (19 against the order reasoned, 5 where a skipped step was bridged) and 7 against links the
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
        Each project was forecast from the other thirteen&rsquo;s records, leave-one-out, as fourteen projects are too
        few to split in time; C2015-22 is not forecast, as one of its steps occurs in no other project. The model is
        set against the process baseline, the model with neither descriptors nor context, and each step against the
        plain median of its past records. The reference
        class forecast has nothing to match on, as no two projects select the same nodes, so the plan scaled by the
        other projects&rsquo; ratio of actual to planned stands in for it. A project&rsquo;s duration is accumulated
        along the master&rsquo;s paths, so it moves with the arcs; it is also scored as the total hours worked, the
        steps summed, which no arc touches. The typical error and calibration are as the coverage report defines them (its Section 3.4).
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
          The seventeen IT projects not used were mapped onto the master afterwards, to see how far the same steps
          recur. Each activity was taken as an existing step, a new step where the work has none, or not placed
          where its name does not say what work it is, every judgement recorded, the master unchanged. The SAP
          implementation was declared beforehand as not expected to fit.
        </p>
        <p className="paper-todo">
          Table: per project, the share of activities and of planned cost at an existing step, at a new step and
          not placed, the SAP implementation on its own line; one line on what share of the work lands on an
          existing step.
        </p>
      </>
    ),
    contexts: { tool: none('Not recorded.'), material: none('Not recorded.') },
};
