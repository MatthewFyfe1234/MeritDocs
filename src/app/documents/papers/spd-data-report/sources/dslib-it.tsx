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
      ...assigned('The schedules assign each activity’s team.'),
      floors: none('Employees are lettered per project.'),
      forecasting: { status: 'tested', error: 61, over: 0.23, note: 'Wide; 3 of 13 over, within chance.' },
      descriptors: { status: 'tested', error: 28, over: 0.23, note: 'Each activity’s planned cost carries the gain.' },
      unimodal: none('Too few records per step.'),
      'descriptors-categorical': none('None recorded.'),
      materials: none('None recorded.'),
      dependent: none('Cost is hours times a rate, so depends on duration alone.'),
      'context-agent': none('Employees are lettered per project.'),
      'context-hour': none('Dated by day.'),
      'exposure-level': none('Employees are lettered per project.'),
      pooled: none('Employees are lettered per project.'),
      transfer: none('One kind of project.'),
      contracts: { status: 'tested', note: 'Job totals a little narrow, 0.28 over at r = 0.8.' },
      extension: none('Schedules are fixed at the baseline.'),
      'extension-effects': none('Schedules are fixed at the baseline.'),
      reissue: { status: 'partial', note: 'Re-issued contracts nearer calibration, on few jobs.' },
      reforecast: { status: 'partial', note: 'No whole-project forecast to compare.' },
      'earned-value': { status: 'tested', note: 'Behind at the first period, 21% against 13%; level after.' },
      downstream: none('Employees are lettered per project.'),
      'progress-outputs': none('No products recorded.'),
      'progress-telemetry': none('None recorded.'),
      deviations: none('Too few projects.'),
      'job-whole': none('Employees are lettered per project.'),
      'context-spread': none('No context recorded.'),
      'context-apart': none('Employees are lettered per project.'),
      merge: { status: 'partial', note: 'Paths sampled, as close as the medians (43%) and better calibrated (0.23 against 0.31 over).' },
      'sum-percentiles': { status: 'tested', note: 'Summed percentiles too cautious; accumulated, near calibrated.' },
      'next-node': none('Too few projects.'),
    },
    findings: {
      'Forecasting & risk': (
      <>
        <p>
          The step baseline, each step from its past records with neither descriptors nor context, is wide (61% on 13
          projects, 3 of them over at <em>r</em> = 0.8, against 2.6 expected). The count of systems gains little on
          the whole project (58%, 0.23): a system&rsquo;s share of the work varies widely, and where an activity
          names no system the fit reads that as no work, though it means the design was not split. Each
          activity&rsquo;s planned cost, from the baseline schedule, takes the whole project to 27% (0.31), or 28%
          with the planned duration too (0.23), level with the plan scaled by the other projects&rsquo; ratio of
          actual to planned (31%). These are on the duration accumulated along the master&rsquo;s paths, which moves
          with the arcs; on the total hours worked, which no arc touches, the model with the planned work is 43%
          (0.25), on 12 projects. The whole project, forecast from its own past totals, is wider still (84%). In 19
          of 113 steps every actual equals its plan, and those steps are forecast no better than the rest.
        </p>
        <p>
          The schedules assign employees to each activity beforehand, so the team is known before the work. A
          step&rsquo;s hours forecast as the hours per employee times the team does better where the team does the
          work (technical design 58% against 98%, coding 69% against 77%) and worse where it does not (project
          management 57% against 39%). Employees are lettered within each project, so no one&rsquo;s record carries
          across projects, and no test of the agent can be made.
        </p>
        <p>
          A job&rsquo;s steps, added as unrelated, give totals a little narrow for a contract (0.28 over at <em>r</em>
          = 0.8, on 29 jobs), and adding them as running long together does no better. Where several paths meet,
          sampling each path is as close as the critical path of medians (43% each) and better calibrated (0.23
          against 0.31 over at <em>r</em> = 0.8).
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
          During progress, the final cost was forecast at DSLIB&rsquo;s tracking periods and set against the
          workbooks&rsquo; own earned value forecasts. Both start from the cost spent so far: earned value adds the
          plan&rsquo;s remaining cost, scaled by the project&rsquo;s performance so far; the model adds a forecast of
          each step still to do, read from the other projects&rsquo; records. Earned value is the closer at the first period, 13% by the cost
          performance index against 21%; the two are level after, 15% against 18% at the second and 9% against 8% at
          the third (13, 12 and 7 projects). With
          fourteen projects of one kind, the results are indicative only.
        </p>
      </>
      ),
    },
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
          matched with confidence. Minor variations in the activities&rsquo; names  across the projects used were  aligned, as
          listed in the Appendix.
        </p>
        <Figure caption="How often the matched activities recur across the fourteen projects used.">
          <RepeatsChart rows={DSLIB_IT_REPEATS} of={14} />
        </Figure>
        <p>
          Where a project splits an activity by the system it works on (&ldquo;design - dwh&rdquo;, &ldquo;design -
          hp&rdquo;), each was taken at the step for its kind of work, once for each system. Each activity gives one record at its step: its actual duration, in working hours at 8 hours a day, and its
          actual cost, both from the last tracking period. The duration is the activity&rsquo;s elapsed working time,
          from its start to its end, not the effort spent on it. It is attributed to the first employee assigned to it. An
          activity named more than once in a project gives several records at its step.
        </p>
      </>
    ),
    authoring: (
      <>
        <p>
          The master process was taken from the projects&rsquo; schedules (M3, as the coverage report labels
          it). The steps were taken as the schedules&rsquo; activities, matched across projects, not steps
          broken down as the paper sets out; the data fixed the granularity.
        </p>
        <p>
          The schedules record only some arcs (what DSLIB calls links), so 47 of the 59 were reasoned from the
          projects&rsquo; template and how IT delivery depends (design before build, test what is built). Within a
          job, each step passes its product to the next in the job&rsquo;s order, a step a project skips passing it
          on. Between jobs, the design deliverables are each worked from the analysis, test preparation and test
          coordination from the design, test execution runs the cases on the build, and bug fixing&rsquo;s fixes pass
          into the release. Jobs were inferred from the activity names, as no roles are recorded. Three recorded arcs,
          running from a later step back to an earlier one, were left out, as the process cannot loop. Post go-live
          support was left out as aftercare.
        </p>
        <p>
          Project management was taken as level of effort, running alongside the work from the request to the
          handover. It passes on no product the work is done from, so it lies on no path; its two links in the
          schedules, to conceptual and technical design, tie their dates to the kick-off and were left out.
        </p>
        <p>
          In 10 of 14 projects a step begins before one the process puts ahead of it, in 34 pairs: 24 against our
          assumptions (19 against the order we reasoned, 5 where a skipped step was bridged) and 10 against links the
          schedules record, mostly test and fix cycles overlapping and analysis running into design; only 2 are within
          one system. Only starts can be compared, as no delivery of a product is recorded, mostly one or two weeks
          apart. A recorded start may not be when the work began, and an early start may be work on early parts of its
          input, so the arcs are kept, as they reflect how the work depends, and the conflicts are reported as
          findings.
        </p>
        <p>
          The specification was built from the activities recorded: the delivered solution and its parts, each system an instance of its
          part. Each step is brought by one node, bound to the planned cost and duration of its activities from the
          baseline schedule, a system&rsquo;s node to that system&rsquo;s; the solution is bound to the
          project&rsquo;s total planned cost and duration.
        </p>
        <p>
          The data was transformed into the model&rsquo;s form: a master process of 18 steps in 6 jobs, with
          duration and cost as metrics; a master specification of the delivered solution and its parts; 126 agents,
          one per employee per project; a selection per project, read back from the steps that ran (S2); and 476 records of actual duration and cost. Two
          activities with no actuals (C2015-19) have no record, and two of the 18 steps occur in only one project.
        </p>
      </>
    ),
    scoring: (
      <p>
        Each project was forecast from the other thirteen&rsquo;s records, leave-one-out, as fourteen projects are too
        few to split in time; C2015-22 is not forecast, as one of its steps occurs in no other project. The model is
        set against the step baseline, the model with neither descriptors nor context, and each step against the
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
            <strong>No context of time.</strong> The work is dated by day, so neither the hour nor two things at
            once can be read.
          </li>
        </ul>
      </>
    ),
    appendix: (
      <>
        <h2>Appendix: Activity synonyms</h2>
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
      </>
    ),
    contexts: { tool: none('Not recorded.'), material: none('Not recorded.') },
};
