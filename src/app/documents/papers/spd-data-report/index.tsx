import { Bibliography, Cite, Figure, type PaperConfig } from '@/components/paper';
import references from '../references.json';
import { Legend, Summary, toneStyle, type ModeId } from './checklist';
import { makeReport, type Dataset } from './dataset';

/**
 * Supporting reports for the SPD paper: one per data source, each in the same fixed format (./dataset.tsx),
 * checked against the same tests (./checklist.tsx), and a central report combining their checklists.
 * Each source's `doc` is its key in App.tsx's documents record.
 */
const none = (note: string) => ({ status: 'not testable' as const, note });

/** The self-selection rows, not testable where the source's work is assigned. */
const assigned = (note: string) => ({
  'selfselect-choice': none(note), 'selfselect-outcome': none(note), 'selfselect-bias': none(note),
});

/** The Authoring and Derivation rows, which hold for every source built. */
const built = (projects: string, steps: number) => ({
  build: {
    status: 'tested' as const,
    note: `${projects} projects and ${steps} steps, authored without changing the model; the steps are the units the source records, not steps broken down as the model intends.`,
  },
  derivation: {
    status: 'tested' as const,
    note: 'Each project’s selection derives the steps recorded for it, the specification being built from the records.',
  },
});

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

// In SPD2's order and with its names, so a dataset reads the same in the app, the home page and the reports.
// modes: how each source's model is got (checklist.tsx modes), read from its importer.
const sources: (Dataset & { doc: string; modes?: ModeId[] })[] = [
  { name: 'Generic', slug: 'Generic', doc: 'spd-data-generic', tone: 'grey', checklist: {} },
  {
    name: 'DSLIB IT', slug: 'DSLIB-IT', doc: 'spd-data-dslib-it', modes: ['plans', 'ran'],
    checklist: {
      ...built('14', 18),
      ...assigned('The schedules assign each activity’s team.'),
      floors: none('Employees are lettered per project.'),
      forecasting: { status: 'tested', error: 58, over: 0.31, note: 'Wide; 4 of 13 over, within chance.' },
      descriptors: { status: 'tested', error: 33, over: 0.25, note: 'Each activity’s planned cost carries the gain.' },
      unimodal: none('Too few records per step.'),
      'descriptors-categorical': none('None recorded.'),
      materials: none('None recorded.'),
      dependent: none('Cost is hours times a rate, so depends on duration alone.'),
      'context-agent': none('Employees are lettered per project.'),
      'context-hour': none('Dated by day.'),
      'exposure-level': none('Employees are lettered per project.'),
      pooled: none('Employees are lettered per project.'),
      transfer: none('One kind of project.'),
      contracts: { status: 'tested', note: 'Job totals too narrow, 0.32 over at r = 0.8.' },
      extension: none('Schedules are fixed at the baseline.'),
      'extension-effects': none('Schedules are fixed at the baseline.'),
      reissue: { status: 'partial', note: 'Re-issued contracts nearer calibration, on few jobs.' },
      reforecast: { status: 'partial', note: 'No whole-project forecast to compare.' },
      'earned-value': { status: 'tested', note: 'Behind at the first period, 30% against 12%; level after.' },
      downstream: none('Employees are lettered per project.'),
      'progress-outputs': none('No products recorded.'),
      'progress-telemetry': none('None recorded.'),
      deviations: none('Too few projects.'),
      'job-whole': none('Employees are lettered per project.'),
      'context-spread': none('No context recorded.'),
      'context-apart': none('Employees are lettered per project.'),
      merge: { status: 'partial', note: 'Paths sampled, better calibrated (0.26 against 0.35 over) but further off (54% against 50%).' },
      'sum-percentiles': { status: 'tested', note: 'Summed percentiles too cautious; accumulated, near calibrated.' },
      'next-node': none('Too few projects.'),
    },
    findings: {
      'Forecasting & risk': (
      <>
        <p>
          The baseline, each step from its past records with neither descriptors nor context, is wide (58% on 13
          projects, 4 of them over at <em>r</em> = 0.8, against 2.6 expected). The count of
          subsystems gains little on the whole project (53%, 0.33) and is no better than the plain median at the
          steps it scales: coding 92% against 94%, technical design 99% against 95%, test execution 89% against
          56%. A subsystem&rsquo;s share of the work varies widely, and where an activity names
          no subsystem the fit reads that as no work, though it means the design was not split. Each activity&rsquo;s planned cost, from the baseline
          schedule, takes the whole project to 33% (0.25), or 34% with the planned duration too (0.17), level with the
          plan scaled by the other projects&rsquo; ratio of actual to planned (30%). The whole project,
          forecast from its own past totals, is wider still (84%). In 19 of 113 steps every actual copies its plan,
          and those steps are forecast no better than the rest.
        </p>
        <p>
          The schedules assign employees to each activity beforehand, so the team is known before the work. A
          step&rsquo;s hours forecast as the hours per employee times the team does better where the team does the
          work (technical design 58% against 98%, coding 69% against 77%) and worse where it does not (project
          management 57% against 39%). Employees are lettered within each project, so no one&rsquo;s record carries
          across projects, and no test of the agent can be made.
        </p>
        <p>
          A job&rsquo;s steps, added as unrelated, give totals too narrow for a contract (0.32 over at <em>r</em> =
          0.8): within a job the steps run long together. Where several paths meet, sampling each path is better
          calibrated than the critical path of medians (0.26 against 0.35 over at <em>r</em> = 0.8) but further off
          (54% against 50%).
        </p>
      </>
      ),
      Control: (
      <>
        <p>
          Where a job&rsquo;s steps grow after it has begun, as read from when each step&rsquo;s
          work started, its contract re-issued from the grown selection runs over 27% of the time at <em>r</em> =
          0.8, against 55% for the contract offered when the job began, on 22 jobs.
        </p>
        <p>
          During progress, the final cost was forecast at DSLIB&rsquo;s tracking periods and set against the
          workbooks&rsquo; own earned value forecasts. Both start from the cost spent so far: earned value adds the
          plan&rsquo;s remaining cost, scaled by the project&rsquo;s performance so far; the model adds a forecast of
          each step still to do, read from the other projects&rsquo; records. Earned value is the closer at the first period, 30% against 12% by the
          cost performance index; the two are level after, 16.0% against 16.7% at the second and 12.8% each at the
          third (12, 11 and 6 projects). With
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
          Fourteen of the 31 projects were used (C2015-10 to 16 and 18 to 24), because they were
          carried out within a single organisation, so their activities follow a similar template. The same work carries
          similar names across them and could be matched. The other seventeen were left out, as their activities
          could not be matched to the fourteen&rsquo;s with confidence. The other two of that organisation&rsquo;s
          projects (C2015-17 and 26) depart from its template: one is broken down differently, and one is an SAP
          build. The remaining fifteen, each a single project from another
          organisation, name their work in their own terms, so their activities do not repeat across projects.
        </p>
        <p>
          Planners named activities in their own words, sometimes in Dutch, so the same work was matched across
          projects by name (listed in the Appendix); without it there is little repetition, so little can
          be forecast. An activity done for one subsystem was taken at the step for its kind of work, once per subsystem.
        </p>
        <Figure caption="How often the matched activities recur across the fourteen projects used.">
          <RepeatsChart rows={DSLIB_IT_REPEATS} of={14} />
        </Figure>
        <p>
          Each activity gives one record at its step: its actual duration, in working hours at 8 hours a day, and its
          actual cost, both from the last tracking period. The duration is the activity&rsquo;s elapsed working time,
          from its start to its end, not the effort spent on it. It is attributed to the first employee assigned to it. An
          activity named more than once in a project gives several records at its step.
        </p>
      </>
    ),
    authoring: (
      <>
        <p>
          The model&rsquo;s steps were taken as the schedules&rsquo; activities, matched across projects, not steps
          broken down as the paper sets out; the data fixed the granularity.
        </p>
        <p>
          The schedules record only some arcs (what DSLIB calls links), so 47 of the 61 were reasoned from the
          projects&rsquo; template and how IT delivery depends (design before build, test what is built). Within a
          job, each step passes its product to the next in the job&rsquo;s order, a step a project skips passing it
          on. Between jobs, the design deliverables are each worked from the analysis, test preparation and test
          coordination from the design, test execution runs the cases on the build, and bug fixing&rsquo;s fixes pass
          into the release. Jobs were inferred from the activity names, as no roles are recorded. Three recorded arcs,
          running from a later step back to an earlier one, were left out, as the process cannot loop. Post go-live
          support was left out as aftercare.
        </p>
        <p>
          The specification was taken as the delivered solution and its parts, each subsystem an instance of its
          part, each step on a node of its own bound to the step&rsquo;s planned cost and duration, and the solution
          bound to its total planned cost and duration.
        </p>
        <p>
          The data was transformed into the model&rsquo;s form: a master process of 18 steps in 6 jobs, with
          duration and cost as metrics; a master specification of the delivered solution and its parts; 126 agents,
          one per employee per project; a selection per project; and 476 records of actual duration and cost. Two
          activities with no actuals (C2015-19) have no record, and two of the 18 steps occur in only one project.
        </p>
      </>
    ),
    quality: (
      <p>
        The actuals show signs of being typed in: in 19 of 113 steps every actual equals its
        plan, and hours bunch on whole days (18% on multiples of 8, against 12% by chance) and on tens (16%, against 10%).
        In 10 of 14 projects a step begins before one the process puts ahead of it, in 37 of 190 pairs: 25 against
        our assumptions (19 against the order we reasoned, 6 where a skipped step was bridged), and 12 against links
        the schedules record, mostly test and fix cycles overlapping and analysis running into design. The arcs most
        contradicted (projects in order against out of it) are where testing and fixing meet: bug fixing to test
        execution (3 against 3), test preparation to test execution (4 against 2) and technical design to test
        preparation (2 against 2). The arcs are
        kept, as they reflect how the work depends; the records, probably typed in after the fact, more likely show work
        starting on early parts of its input. Only starts can be compared, at the tracking&rsquo;s weekly
        grain, as no delivery of a product is recorded.
      </p>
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
          Activities done for one subsystem are taken at technical design, coding or test execution, once per
          subsystem: AIA, data, DMS, DWH, ESB, extra fields, HP, iPad, ISP, MF, OMS, personal page, progress,
          distribution channel, stored procedures and TGL.
        </p>
      </>
    ),
    contexts: { tool: none('Not recorded.'), material: none('Not recorded.') },
  },
  {
    name: 'DSLIB housing', slug: 'DSLIB-Housing', doc: 'spd-data-dslib-housing',
    modes: ['plans', 'ran', 'before'],
    contexts: {
      agent: none('No resources recorded.'), tool: none('No resources recorded.'),
      material: none('No resources recorded.'), hour: none('Dated by day.'),
      weekday: none('The estate ran in five-day slots.'), deadline: none('None recorded.'),
    },
    checklist: {
      ...built('16', 36),
      ...assigned('No resources recorded.'),
      floors: none('No resources recorded.'),
      forecasting: { status: 'tested', error: 12, over: 0.06, note: 'Cautious.' },
      descriptors: { status: 'tested', error: 5, over: 0.25, note: 'Each activity’s planned cost carries the gain.' },
      unimodal: none('Too few records per step.'),
      'descriptors-categorical': none('None recorded.'),
      materials: none('None recorded.'),
      dependent: { status: 'partial', note: 'The cost so far adds little.' },
      'exposure-level': none('No resources recorded.'),
      pooled: none('No resources recorded.'),
      transfer: { status: 'not yet run', note: 'The single houses from the estate’s finishing.' },
      contracts: { status: 'tested', note: 'Trade totals too narrow, 0.29 over at r = 0.8.' },
      extension: none('Schedules are fixed at the baseline.'),
      'extension-effects': none('Schedules are fixed at the baseline.'),
      reissue: { status: 'partial', note: 'Re-issued nearer calibration; when steps were known is not recorded.' },
      reforecast: { status: 'tested', note: 'Holds as the build goes on.' },
      'earned-value': { status: 'tested', note: 'Level overall; ahead mid-build, 2.8% against 5.4%.' },
      downstream: none('No resources recorded.'),
      'progress-outputs': { status: 'tested', note: 'Which inputs have arrived adds nothing to the time elapsed.' },
      'progress-telemetry': none('None recorded.'),
      deviations: { status: 'partial', note: 'Too few houses to separate.' },
      'job-whole': none('No resources recorded.'),
      'context-spread': none('No context recorded.'),
      'context-apart': none('No resources recorded.'),
      'cold-start': { status: 'tested', note: 'The plan mixed with three houses’ records, 11% and 0.23.' },
      'along-paths': { status: 'tested', note: 'Duration along the process 8% against the sum’s 28%.' },
      'sum-percentiles': { status: 'tested', note: 'Summed percentiles too cautious (0.06 over); accumulated, calibrated.' },
    },
    source: (
      <p>
        DSLIB v3.4 <Cite id="batselier2015" /> holds sixteen houses built by one contractor and submitted together
        (C2016-11 to 26), each a workbook of activities with planned and actual durations and costs, tracked over
        several periods. The source was chosen because the series is the one among DSLIB&rsquo;s construction
        projects whose activities repeat across projects, and because its workbooks carry the library&rsquo;s own
        earned value forecasts at each tracking period, against which the model&rsquo;s can be set.
      </p>
    ),
    quality: (
      <p>
        DSLIB grades every house&rsquo;s project and tracking data green for authenticity. The actuals were typed
        into the tracking after the fact: durations are whole days, 67% on multiples of five, the estate&rsquo;s
        five-day slots. In 4 of the 16 houses a step began before one the process puts ahead of it, 32 of 727
        pairs, each against a link the schedules record, such as floor insulation after screed.
      </p>
    ),
    preparation: (
      <p>
        All sixteen houses of the series were used: four single houses built whole (C2016-11 to 14), the structural
        work of a fifth (C2016-15), and the finishing of eleven houses on one estate (C2016-16 to 26), 24 activities
        in every estate house. The same contractor&rsquo;s care centre (C2016-27 to 34) was left out, as its
        activities do not repeat. Cost was taken as the metric, as the estate&rsquo;s durations ran to plan in fixed
        five-day slots while every house&rsquo;s costs were tracked and deviate; duration was kept for the order of
        the work. The single houses&rsquo; activities, named in Dutch in the planners&rsquo; own words, were matched
        to the estate&rsquo;s by name (listed in the Appendix), some by judgement where the names differ, as tiling
        taken as flooring, and each structural phase&rsquo;s activities taken as its one step. Each
        activity tracked gives one record per metric at its step, its actual cost and duration from the last
        tracking period, the duration its elapsed working days; an activity with no actuals gives none. Each house was forecast from the other fifteen,
        all being built in parallel from March 2016.
      </p>
    ),
    authoring: (
      <p>
        The steps were taken as the kinds of activity, 36 in 13 trades&rsquo; jobs. Of the 79 arcs, 24 were
        reasoned: within a trade, each step passes its product to the next in the order the schedules mostly agree
        with, a step a house skips passing it on; between trades, each link the schedules record. Twelve links
        running backwards in that order, mostly where the single houses&rsquo; order differs from the
        estate&rsquo;s, and two that jumped a step within a trade, were left out. The specification was taken as the
        house, its structure and its finishing, each step on a node of its own bound to the step&rsquo;s planned
        cost, and the house bound to its total planned cost. An estate house derives the finishing, a single house
        the structure and the finishing, and C2016-15 the structure alone: 7 distinct processes, and 986 records. No
        resources are recorded: the trades do the work, unnamed.
      </p>
    ),
    findings: {
      'Forecasting & risk': (
      <>
        <p>
          The baseline, each step from its past records with neither descriptors nor context, is cautious (12%, 0.06
          over at <em>r</em> = 0.8). Each activity&rsquo;s planned cost, the one descriptor, takes the house to 5%,
          the whole house on its total planned cost to 6%; the contractor&rsquo;s plan itself is closer still for most
          houses (0.4% to 5%), priced from the bill of quantities and quotes the library does not hold. It is not
          closer for the first batch, 18% to 19% over plan in every house, which the model corrects to 13% to 15%.
          With no quantities recorded, no unit rate can be learnt, and the plan&rsquo;s price is what scales each
          step. Where the trace is empty, mixing the plan with the first few houses&rsquo; records beats either alone
          (11% after three houses, 0.23 over).
        </p>
        <p>
          The order of the work matters here, as nowhere else in the sources: 94% of houses overlap their steps, and
          duration forecast along the process is 8% against 28% for the steps&rsquo; plain sum. Within a trade the
          steps run over together, so a trade&rsquo;s steps added as unrelated give totals too narrow for a contract
          (0.29 over at <em>r</em> = 0.8).
        </p>
      </>
      ),
      Control: (
      <>
        <p>
          Re-issuing a trade&rsquo;s contract as its steps are reached brings it
          from 0.90 over at <em>r</em> = 0.8 to 0.29, though which steps were known from the start is not recorded,
          so how often a house&rsquo;s selection truly grew cannot be read.
        </p>
        <p>
          During progress, the cost still to come is forecast at 4% to 6% from the activities that remain, against a
          whole-house forecast given the cost so far that degrades from 6% to 36% as the build goes on. Earned value
          adds to the cost so far the plan&rsquo;s remaining cost, scaled by the house&rsquo;s performance so far,
          where the model adds a forecast of each activity still to do, read from the other houses&rsquo; records.
          Against earned value at the same checkpoints, the plan&rsquo;s cost still to do is best early (2% to 4%); earned
          value&rsquo;s performance index then carries early overruns forward and doubles its error mid-build (8% to
          10%), where the model holds at 4% to 5% and is closer in 9 to 12 of 15 houses. At the library&rsquo;s own
          tracking periods, against the workbooks&rsquo; forecasts of the final cost, the model leads at the second
          (2.8% against 5.4% by the cost performance index, closer in 11 of 16), and the plan (PF = 1) is best
          overall (0.7% to 3.6%). Sixteen houses of one contractor make the results indicative only.
        </p>
      </>
      ),
    },
    appendix: (
      <>
        <h2>Appendix: Activity synonyms</h2>
        <p>Each step, and the activity names matched to it.</p>
        <ul>
          <li><strong>Ventilation, phase 1:</strong> f1 ventilatie, leidingen vent, leidingen ventilatie.</li>
          <li><strong>Ventilation, finishing:</strong> afw ventilatie, afwerken ventilatie.</li>
          <li><strong>Sanitary and heating, phase 1:</strong> f1 san/cv, leidingen san/cv/wp, leidingen san/wp/cv.</li>
          <li><strong>Sanitary and heating, finishing:</strong> afw san/cv, afwerken cv/wp, afwerken sanitair, bad en douche, bad &amp; douche.</li>
          <li><strong>Underfloor heating:</strong> vloerverwarming, leidingen vloerverwarming.</li>
          <li><strong>Electrics, phase 1:</strong> f1 elektr, leidingen electro.</li>
          <li><strong>Electrics, finishing:</strong> afw elektr, afwerken electro, verlichting, programmatie domotica.</li>
          <li><strong>Plastering:</strong> f1 pleister, plakwerken, voorbereiding+gyplat.</li>
          <li><strong>Screed:</strong> chape, chapes, chapes/uitvullingen.</li>
          <li><strong>Flooring:</strong> vloerwerken, tegelwerken.</li>
          <li><strong>Interior joinery:</strong> binnenschrijnwerk, binnendeuren/uitbekleding, binnendeuren/uitbekledingen, buisbek/zoldluik/platen zold/stijl, karwei binnenschrijnwerk.</li>
          <li><strong>Stairs:</strong> trappen, trap.</li>
          <li><strong>Kitchen:</strong> keuken, keuken (laminaat, kasten).</li>
          <li><strong>Water connection:</strong> aansluiting water, diepsondering, bron en aansluiting.</li>
          <li><strong>Services preparation:</strong> betonplexplaten, uzl, slijpen technieken / boringen, slijpen technieken/boringen.</li>
          <li><strong>Solar:</strong> pv panelen, zonneboiler, zonnepanelen.</li>
          <li><strong>Odd jobs:</strong> karweien, karweiploeg, rest.</li>
        </ul>
        <p>
          Each structural phase&rsquo;s activities are taken as its one step: preparation (voorbereiding),
          foundations (funderingen), shell (ruwbouw), roof (dakwerken), exterior joinery (buitenschrijnwerk) and
          site works (omgevingswerken).
        </p>
      </>
    ),
  },
  {
    name: 'MIMIC-IV', slug: 'MIMIC', doc: 'spd-data-mimic',
    modes: ['reasoned', 'observed', 'ran', 'before'],
    contexts: { weekday: none('Dates are shifted per patient.') },
    checklist: {
      ...built('20,775', 7),
      ...assigned('Care is assigned, not chosen.'),
      floors: { status: 'tested', note: 'Admitted caregivers overrun less.' },
      forecasting: { status: 'tested', error: 42, over: 0.22, note: 'Calibrated.' },
      descriptors: { status: 'partial', error: 42, over: 0.22, note: 'Age and weight add nothing.' },
      unimodal: {
        status: 'tested',
        note: 'The operation’s second mode goes with the descriptors; pre-op’s survives, likely patients taken straight to theatre, which no descriptor records.',
      },
      'descriptors-categorical': { status: 'tested', error: 36, over: 0.19, note: 'The case type and admission carry the gain.' },
      'metric-kind': { status: 'tested', note: 'The discharge destination, a category, forecast calibrated.' },
      selection: { status: 'partial', note: 'Its gain is the care settings, known only once the course is.' },
      materials: { status: 'tested', note: 'Insulin, heparin and enoxaparin doses follow the patient’s state.' },
      dependent: { status: 'tested', note: 'Fifteen responses forecast, calibrated.' },
      'context-agent': {
        status: 'tested', error: 39, over: 0.21, from: 42,
        note: 'The caregiver, as caregivers follow the case; nothing beyond the descriptors.',
      },
      'context-tool': { status: 'tested', error: 42, over: 0.22, from: 42, note: 'The ventilator’s make adds nothing.' },
      'context-material': {
        status: 'partial', error: 42, over: 0.22, from: 42,
        note: 'Sedation adds nothing to the stay; the dose given halves a treated response’s error.',
      },
      'context-hour': { status: 'tested', error: 40, from: 42, note: 'The hour, as it follows the case.' },
      'context-other': {
        status: 'tested', error: 38, from: 42,
        note: 'The service holding the patient, as it follows the case; the skillsets consulted add nothing to the stay, but name the destination better (44% to 48% taken).',
      },
      'exposure-level': none('Dates shifted per patient.'),
      pooled: {
        status: 'partial', error: 38, from: 42,
        note: 'As the caregiver alone; beside the descriptors, nothing (37% to 39%).',
      },
      transfer: { status: 'tested', note: 'Mixing a type’s own with the others’ is never the worse of the two.' },
      contracts: {
        status: 'tested', note: 'Job totals calibrated (42%, 0.20 over at r = 0.8); care is assigned, not taken.',
      },
      extension: { status: 'tested', note: 'Steps added in the order care began, all kept.' },
      'extension-effects': { status: 'tested', note: 'The ED doctor’s decision adds intensive care.' },
      reforecast: { status: 'partial', note: 'The whole stay leads early, the steps late.' },
      'earned-value': none('No plan recorded.'),
      downstream: { status: 'partial', note: 'Only the admitting doctor and the operation.' },
      'progress-outputs': { status: 'tested', note: 'Which inputs have arrived adds nothing to the time elapsed.' },
      'progress-telemetry': { status: 'tested', note: 'Ventilator settings follow protocol, so add nothing.' },
      deviations: { status: 'tested', note: 'A warning doubles the chance of an overrun.' },
      'context-spread': { status: 'tested', note: 'The hour’s spread persists (0.76), the caregiver’s weakly (+0.25).' },
      'context-apart': { status: 'partial', note: 'The ventilator’s make, within like cases; confounded.' },
      'along-paths': { status: 'tested', note: 'Care runs in turn, so the path and the sum agree.' },
      'interaction': { status: 'tested', note: 'No interaction: flat.' },
      'next-node': { status: 'tested', note: 'Brier skill 0.61.' },
    },
    source: (
      <p>
        MIMIC-IV 3.1 <Cite id={['johnson2024mimic', 'johnson2023mimic', 'pollard2026physionet']} />, published on
        PhysioNet under credentialed access, holds the
        admissions to the Beth Israel Deaconess Medical Center, Boston, with their transfers between care units,
        procedures in intensive care, orders and charting, each timed by the hospital&rsquo;s systems. It was chosen
        for the most complete trace found: caregivers, devices, drugs and fluids are named on each record, and
        bedside readings are taken by machine. The data is kept out of the repository, and only aggregate results
        are reported.
      </p>
    ),
    quality: (
      <p>
        Transfers and charting are timed by the hospital&rsquo;s systems as the care happened, to the minute; 1% of
        durations fall on whole hours. In 6 stays a step began before one the process puts ahead of it, 9 of 52,276
        pairs. The dates are shifted per patient, one random offset each, keeping the intervals within a stay and the
        hour of day but losing the weekday, the season and the order of a caregiver&rsquo;s work across patients.
      </p>
    ),
    preparation: (
      <p>
        Every admission of three case types was used, chosen by billing group: coronary bypass, renal failure, and
        septicaemia or severe sepsis, 20,775 admissions. Left out, and counted, were admissions with no theatre or
        cardiac intensive care recorded for a bypass, with no care recorded in the emergency department, intensive
        care or a ward, with a step whose span has no end or ends before it starts (251), and with no weight recorded
        (2,575). Each step was timed by the events that start and end it, the transfers for the emergency department
        and the wards, theatre to the intensive care unit&rsquo;s first event, and ventilation to its end, so its duration is
        elapsed time, any waiting within the step included. The step
        was attributed to whoever ordered or charted most during it, the provider ordering most on the day of surgery
        standing in for the surgeon, who is not recorded. Each record is one metric&rsquo;s value at a step; the
        dose and the response it is given for are recorded at the step they occur in. Each admission was forecast
        from every other, 500 tested, evenly spaced through the 20,775, the shifted dates ruling out blocks in time.
      </p>
    ),
    authoring: (
      <>
        <p>
          The steps were taken from a model of the hospital, cut down to what the data time: emergency assessment,
          pre-operative workup and the operation, ventilation and weaning, intensive care, ward care before intensive
          care and ward care, 7 steps in 4 jobs. A patient admitted to a ward who deteriorates there takes ward care
          before intensive care, so that the ward after intensive care is fed by it alone.
        </p>
        <p>
          Each of the 18 arcs is a move between steps the stays make, carrying the patient, named for the move; one
          was reasoned, from ward care before intensive care to the ward after it. The specification was taken as the
          patient, with age, weight and whether the admission was planned; the condition, bypass with its grafts and
          ventilation after surgery, renal failure or sepsis; and the care settings, each its own node as a case may
          not need it. The care settings are read back from the transfers, so each stay&rsquo;s course of care is
          known to both the model and the whole-stay forecast in advance. The data was transformed into the
          model&rsquo;s form: 14 distinct processes from 24 distinct selections; 3,697 agents, 3 tools (the
          ventilator, the non-invasive ventilator and the CRRT machine) and 210 materials, the drugs and fluids given.
        </p>
      </>
    ),
    findings: {
      'Forecasting & risk': (
      <>
        <p>
          The baseline, each step from its past records with neither descriptors nor context, is calibrated (42%,
          0.22 over at <em>r</em> = 0.8, on 500 stays). The case type and how the patient was admitted carry the
          gain (36%, 0.19); age and weight add nothing, alone or with them (36% with both). Pre-operative workup
          gains most, 48% against the plain median&rsquo;s 90%. The whole stay, forecast on the same descriptors, is
          as close (37%, 0.19): where the time is, in intensive care and on the wards, the case type says little. At
          admission, with the course of care not yet known, the model mixing its forecasts over the courses past stays
          took, the whole stay leads (39% against 41%). Matching past stays on the nodes selected, rather than the
          case type alone, gives 38% against 41%, but the gain is the care settings, read back from the transfers:
          on the nodes known at admission it is 41%, as on the case type. Renal failure, forecast from the other case
          types&rsquo; shared steps, does well from the start (44%), its own stays catching up only by a hundred;
          sepsis does not, its stays running longer in the same settings, nor bypass, whose intensive care and ward
          differ from the medical stays&rsquo;. Mixing a type&rsquo;s own stays with the others&rsquo;, in proportion
          to how many it has, is never the worse of the two, and better calibrated early (bypass with two of its own,
          0.05 over at <em>r</em> = 0.8 against 0.47).
        </p>
        <p>
          Context adds little to the time a stay takes. A caregiver&rsquo;s or device&rsquo;s own records can bear on
          a step only where they set its time: not where the time is prescribed, as for a booked appointment, nor
          where the step waits on another discipline or on the hospital&rsquo;s resources, as a nurse caring for a
          patient until theatre is free. Most of the stay&rsquo;s steps are of the second kind, bounded by transfers.
          Alone, against the baseline, the attributed caregiver, the hour and the service take the whole stay
          from 42% to 39%, 40% and 38%; the ventilator&rsquo;s make and the sedation given nothing. Added to the descriptors, each
          leaves the forecast at 36% to 37%, as with none: caregivers, hours and services follow the case, and carry
          what the case type already says. A caregiver&rsquo;s own records are
          too few to help: mixed with everyone&rsquo;s they take the whole stay from 37% to 39%, and alone to 44%.
          The emergency department is the step its doctors most control, the admit order coming a median 0.8 hours
          before the patient leaves, and it is where a doctor&rsquo;s own records help most, the step&rsquo;s error
          falling from 39% to 34% for doctors with few records. Caregivers are attributed by
          who ordered or charted most, not recorded as responsible, which blurs any effect of their own. The
          ventilator&rsquo;s make separates runs (16% longer on one make within like cases), but its choice follows
          the patient.
        </p>
        <p>
          Where context does bear is on what a step produces. Fifteen responses, the change in a reading after a drug,
          a fluid or a run on a machine, are forecast from the level before and the dose, all calibrated (0.18 to 0.24
          over at <em>r</em> = 0.8): haemodialysis takes potassium&rsquo;s error from 0.50 to 0.28, CRRT
          creatinine&rsquo;s from 1.30 to 0.68, heparin&rsquo;s next PTT from 22 to 17. For the patients given
          magnesium, knowing the dose halves the error (0.32 to 0.15) and brings the forecast near calibration (0.60
          to 0.26 over), the untreated unchanged. Most of the gain is the level before, the dose being set to the
          patient. The patient&rsquo;s state sets the dose itself where a scale applies: insulin&rsquo;s dose follows
          the glucose, rising from 2 units under 136 to 6 above 236, and is forecast from it at 1.4 units against 2.0
          for the plain median, calibrated (0.22 over). The patient&rsquo;s weight sets others: a first heparin
          infusion&rsquo;s rate is forecast at 214 units an hour against 250 without it, enoxaparin&rsquo;s dose at
          14 mg against 20, and vancomycin&rsquo;s daily dose, with the creatinine, at 396 mg against 500, all
          calibrated. Magnesium and potassium repletion are mostly fixed doses. A CRRT filter wears with use, its pressure rising from 66 to 85, and at the same point in a run
          a fresh filter&rsquo;s is lower (68 against 84).
        </p>
        <p>
          The care each discipline gives, summed as a job, is
          calibrated (0.20 over at <em>r</em> = 0.8). Criteria on
          performance admit caregivers who overrun less (0.12 over at <em>r</em> = 0.8, against 0.25 for those
          excluded).
        </p>
      </>
      ),
      Control: (
      <>
        <p>
          Decisions taken during the stay extend it. The emergency doctors sending fewest patients to intensive care
          send 33%, those sending most 62%, persistently, and each intensive care stay adds about 95 hours. The
          likelihood of a further node, read from the stays with the same selection so far, beats the base rate
          (Brier skill 0.59). Where the patient goes on discharge, a category, is forecast from the skillsets consulted
          on the ward: two days into the ward stay, the consults so far raise the skill of forecasting home from +0.06
          on the descriptors alone to +0.14, and hospice from +0.01 to +0.09, calibrated (a 37% forecast of home
          comes true 39% of the time); a rehabilitation consult by then cuts the chance of going home from 43% to 7%.
          The disciplines bear on what the stay produces, not on how long it takes. During progress, the whole stay
          given the hours spent leads after one and two steps,
          and the steps after four and five (25% against 31%), both knowing the care settings in advance. With half a
          stay&rsquo;s steps done, a step running over doubles the chance the stay will (35% against 19%), and the
          steps&rsquo; sum running over a little more (39%).
        </p>
      </>
      ),
    },
  },
  {
    name: 'Moodle (TAWOS)', slug: 'Moodle', doc: 'spd-data-moodle',
    modes: ['workflow', 'observed', 'ran', 'before'],
    checklist: {
      'exposure-level': { status: 'partial', note: 'Testers 7% quicker per doubling of experience; others unclear.' },
    },
    contexts: {
      agent: { status: 'partial', note: 'The integrator: in-progress error 172% to 100%, a quick test outside the model.' },
      weekday: { status: 'tested', note: 'Weekday joined: integration error 66% to 53%, testing 80% to 55%.' },
      tool: none('Not recorded.'),
      material: none('Not recorded.'),
    },
  },
  {
    name: 'Loan applications (BPIC 2012)', slug: 'BPIC2012', doc: 'spd-data-bpic2012', checklist: {},
    modes: ['workflow', 'observed', 'ran', 'before'],
  },
  {
    name: 'Courts (SCALES)', slug: 'Courts', doc: 'spd-data-courts',
    modes: ['reasoned', 'observed', 'ran', 'before'],
    checklist: {
      'exposure-level': { status: 'partial', note: 'Judges at the close +2.3% per doubling once months are adjusted.' },
      selection: { status: 'partial', note: 'Step by step 58% against case type’s 98%; sixteen points known at filing.' },
      'context-agent': {
        status: 'tested', error: 62, from: 60, note: 'The judge, assigned at random, adds nothing.',
      },
    },
    contexts: {
      deadline: { status: 'partial', note: 'Answers and responses within 0 to 3%, but the deadline is often set mid-step.' },
      hour: none('Docket entries are dated, not timed.'),
      tool: none('Not recorded.'),
      material: none('Not recorded.'),
    },
  },
  {
    name: 'San Francisco buildings (DBI)', slug: 'SF-Buildings', doc: 'spd-data-sf-buildings', checklist: {},
    modes: ['reasoned', 'ran', 'before'],
  },
  {
    name: 'Mine inspections (MSHA)', slug: 'MSHA', doc: 'spd-data-msha', checklist: {},
    modes: ['reasoned', 'found', 'before'],
  },
  {
    name: 'Humanitarian mapping (HOT)', slug: 'HOT', doc: 'spd-data-hot', checklist: {},
    modes: ['workflow', 'fixed', 'before'],
  },
  {
    name: 'Avian influenza outbreaks (WAHIS)', slug: 'WAHIS', doc: 'spd-data-wahis', checklist: {},
    modes: ['reasoned', 'ran', 'before'],
  },
  {
    name: 'Parcel pickups (LaDe, Yantai)', slug: 'LaDe', doc: 'spd-data-lade', checklist: {},
    modes: ['workflow', 'fixed', 'before'],
  },
  {
    name: 'Machine shop (Levy)', slug: 'Machine-Shop', doc: 'spd-data-machine-shop',
    checklist: {
      ...built('225', 10),
      ...assigned('Orders are assigned, not chosen.'),
      forecasting: { status: 'tested', error: 52, over: 0.19, note: 'Wide but calibrated.' },
      descriptors: { status: 'tested', error: 34, over: 0.14, note: 'Quantity carries the gain.' },
      'descriptors-categorical': {
        status: 'tested', error: 48,
        note: 'The part type separates the hours at three steps within similar quantities, but forecasts no better.',
      },
      unimodal: { status: 'partial', note: 'Packing’s second mode goes with the quantity; the weekday adds one back.' },
      materials: none('None recorded.'),
      dependent: none('Orders reject almost no parts.'),
      'context-agent': {
        status: 'tested', error: 50, from: 52,
        note: 'The worker, as workers specialise; nothing beyond the descriptors.',
      },
      'context-tool': { status: 'tested', error: 51, from: 52, note: 'The machine adds a point.' },
      'context-material': none('None recorded.'),
      'context-hour': { status: 'tested', error: 53, from: 52, note: 'The shift adds nothing.' },
      'context-other': {
        status: 'partial',
        note: 'Load adds nothing; the weekday, beside the descriptors, 35% to 38%.',
      },
      'exposure-level': none('Three months of records.'),
      pooled: {
        status: 'partial', error: 49, from: 52, note: 'As the worker alone; beside the descriptors, a point (36% to 35%).',
      },
      transfer: { status: 'tested', note: 'Rare parts forecast from the first orders.' },
      'extension-effects': none('No findings recorded.'),
      reissue: { status: 'tested', note: '16% of jobs extended; re-issued, calibrated where the original runs over.' },
      reforecast: { status: 'tested', note: 'Far ahead of the whole order, calibrated.' },
      'earned-value': none('No plan recorded.'),
      downstream: { status: 'partial', note: 'The machinist bears on the final inspection.' },
      'progress-outputs': none('No products recorded.'),
      'progress-telemetry': none('Parts are reported by workers, not tools.'),
      deviations: { status: 'tested', note: 'Better read across the order.' },
      floors: {
        status: 'tested', note: 'Criteria on performance admit workers who overrun less; on experience, counted from the export only, no gain.',
      },
      contracts: {
        status: 'tested', note: 'Calibrated (0.19 over at r = 0.8).',
      },
      extension: none('No findings recorded.'),
      'job-whole': { status: 'tested', note: 'After the same worker’s step, 0.88 times as long.' },
      thinning: { status: 'tested', note: 'With 90% of each step’s records dropped, 48% to 61%; the whole order no longer forecast.' },
      'context-spread': {
        status: 'tested', note: 'The worker’s spread persists (+0.66 between halves, against +0.55 for the typical value); the machine’s does not.',
      },
      'context-apart': none('Workers and machines go together.'),
      'along-paths': { status: 'tested', note: 'Steps rarely overlap, so the path and the sum agree.' },
      'sum-percentiles': { status: 'tested', note: 'Summed percentiles too cautious (0.18 over); accumulated, calibrated.' },
      interaction: { status: 'partial', note: 'Orders with more distinct steps run over more.' },
      'next-node': { status: 'partial', note: 'No skill (−0.06), a third of orders with a matching past.' },
    },
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, forecast from all workers&rsquo; records in the first half of the dates, is
          calibrated against what its holder did (0.19 over), the inspectors&rsquo; cautious (0.12) and round
          grinding&rsquo;s optimistic (0.27).
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The baseline, each step from its past records with neither descriptors nor context, is wide but
          calibrated (52%, 0.19 over at <em>r</em> = 0.8, on the 155 orders scored). The order&rsquo;s
          quantity carries the gain (34%, 0.14), scaling the operations whose time grows with the batch: turning and
          milling 36% against the plain median&rsquo;s 56%, round grinding 44% against 70%, lapping 48% against 59%;
          flat grinding, laser marking and the checks gain little or nothing. The part&rsquo;s type adds nothing to
          the whole order once quantity is known (35% with both). The whole-order forecast on the same descriptors runs over too often (41%, 0.31).
          Forecast by month from earlier orders only, the model holds (36%, 0.15) and the whole-order forecast does
          worse (55%, 0.45).
        </p>
        <p>
          Alone, against the baseline, the worker takes the order from 52% to 50% and the machine to 51%; the
          shift adds nothing. Added to the descriptors, none sharpens the forecast, each leaving it within two points of the
          descriptors alone: workers specialise, so who did the work says much of the part and quantity the
          descriptors already carry. The work is paced by the machines, each operation runs on one machine or a few,
          and with 225 orders in three months, a split leaves few records. A worker&rsquo;s own records help only at the
          machining check and laser marking, for some workers. Split three ways without falling back to everyone&rsquo;s records, the shift makes the
          order worse (69%). Measured fairly, who did the machining bears on the final inspection (60% to 53%, 13.6%
          of its variation), the one place where the time depends on another person&rsquo;s work.
        </p>
        <p>
          Criteria on performance admit workers who overrun less (0.16 over at <em>r</em> = 0.8, against 0.22 for
          those excluded). With experience counted only from the export&rsquo;s first day, a criterion of 20 reports
          makes the contracts no better (44% against 38%). A rare part is forecast from the operations fitted on all parts from its first
          orders, its own catching up by about ten.
        </p>
      </>
      ),
      Control: (
        <p>
          During progress, the hours still to come after one to six operations are forecast at 32% to 38%, against
          53% to 93% for the whole order given the hours spent, calibrated (0.15 to 0.19), and closer in 82 orders
          against 32 after one operation and 58 against 2 after six. The orders take 31 distinct processes, so which
          operations remain says much of what is left. Pooling each operation across every route, rather than the
          same route only, keeps the forecast calibrated (0.14 to 0.22 over, against 0.18 to 0.31) and forecasts 18
          orders the same route cannot. With half an order done, a summed overrun is followed by a final overrun 78%
          of the time, a single operation&rsquo;s 45%. Where an order&rsquo;s finishing grows after its job has
          begun, in 140 of 878 jobs, the contract offered when the job began runs over 75% of the time at <em>r</em> =
          0.8, and the contract re-issued from the grown selection 24%, near the 20% it allows.
        </p>
      ),
    },
    modes: ['observed', 'ran', 'before'],
    source: (
      <p>
        Production Analysis with Process Mining Technology <Cite id="levy2014" />, published on 4TU.ResearchData,
        holds a machine shop&rsquo;s production reports, exported from its ERP system, for January to March 2012:
        225 work orders (projects), each a batch of one standard part, and 4,543 reports of the operations on them, each naming
        the worker, and the machine where one was used. The source was chosen because its parts recur in fixed
        batches, as in make-to-stock production, and because its reports name both the worker and the machine.
      </p>
    ),
    preparation: (
      <p>
        All 225 work orders and their 4,543 reports were used. By the export&rsquo;s end 175 orders had reached
        packing and the other 50 were in progress; 41 began before the export did, their reports starting after
        machining. The 155 orders that lie whole within the export are those scored, each forecast from every other
        order&rsquo;s records, three months being too short for blocks in time. Forecast instead by month from
        earlier orders only, the model&rsquo;s typical error is 36% against 33% and the whole-order baseline&rsquo;s
        55% against 41%. The machine was removed from each activity&rsquo;s
        name, and the activities grouped by kind into ten operations: turning and milling (with its setups, rework and
        deburring), its check, laser marking, flat grinding, stress relief and nitration, lapping, round grinding
        (with its rework and check), fixes and changes, final inspection and packing. Setup, production and breakdown
        reports were counted alike, the source leaving the report types undefined: setup (S), production (D) and
        breakdown (B) are read from their pattern. A resource was kept only where it names a machine or the oven, the
        quality checks, packing and manual stations naming none. Parts made in fewer than three orders were grouped as
        other parts (44 orders). Each report, a row of the source, gives one record per metric at its operation, its
        hours from start to completion and the parts it rejected, attributed to the worker it names and to the
        machine where it names one. Summed over an operation&rsquo;s reports, the hours stand for its work, not the
        time the order waited between operations, though a worker&rsquo;s reports overlap where two orders run at
        once.
      </p>
    ),
    quality: (
      <p>
        Reports were entered in the ERP system at the machine, their start and completion to the minute, and their
        hours do not bunch on round numbers. In 103 of the 209 orders with two or more steps, a step began before one
        the process puts ahead of it (191 of 2,317 pairs, 8%), most of them laser marking against the grinding (17
        orders each against flat and round grinding, many the same day) and laser marking before final inspection (9
        orders, against 118 in order). Of a worker&rsquo;s reports, 49% overlap another of their own, nearly all
        on another order, as where a machine holds two orders or a worker minds two machines. Reports nested or
        repeated on one order and step count 1.5% of the hours twice; merging them left the forecasts unchanged.
      </p>
    ),
    authoring: (
      <>
        <p>
          The steps were taken as the ten operations, worked in seven jobs, each what one worker does for an order:
          the inspectors check the machining and make the final inspection (the same worker in 95% of orders with
          both), the finishers mark, flat grind and lap, and each other operation is its own job. Setup and production
          were kept in one step, setup being a fixed part of its hours and production growing with the order&rsquo;s
          quantity.
        </p>
        <p>
          The source records which operations an order took, not what each needed, so every arc was reasoned, from
          how the work depends and the order the records mostly take: turning and milling, its check, stress relief and
          nitration, the finishers&rsquo; laser marking, flat grinding and lapping in turn, round grinding, fixes,
          final inspection and packing. Within a job, each step passes its product to the next, a step an order skips
          passing it on. The time orders spend waiting between operations was left out. The forecasts rest on these
          arcs: with half of them dropped, the whole order is forecast at 69% to 443% against 35% as built.
        </p>
        <p>
          The specification was taken as what a work order specifies: the work order, with its quantity, necessitating final
          inspection and packing; its part, the part&rsquo;s type a categorical descriptor (13 types); the
          part&rsquo;s features, each necessitating the operations that make it, machined (turning and milling and
          its check), marked, flat ground, heat treated, lapped and round ground; and a version change, necessitating
          the fixes. The source records the operations, not the features, so each order&rsquo;s features were read
          back from the operations it reached. The data was transformed into the model&rsquo;s form: a master
          process of 10 steps in 7 jobs and 35 arcs, with hours and rejected parts as metrics; 49 workers as agents
          and 27 tools (26 machines and the oven); a selection per order; and 9,086 records, one per report and
          metric.
        </p>
      </>
    ),
  },
  {
    name: 'Tablet batches (pharmaceutical)', slug: 'Tablets', doc: 'spd-data-tablets', checklist: {},
    modes: ['reasoned', 'fixed', 'before'],
  },
];

/** A source whose report is still to follow, in the central report's table. */
const toFollow = toneStyle.red;
const nowrap = { whiteSpace: 'nowrap' } as const;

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
        This report summarises the evidence in support of the claims of the SPD paper, drawn from real records in thirteen
        sources, across ten domains. The sources were chosen to show the model applied across both production (making something new)
        and remediation (bringing something that exists to a desired state). In every domain, work is specified
        and carried out in steps, by agents with tools and materials. Each source contains a limited reflection
        of this, and no single source includes everything needed to evaluate the model in full.
      </p>
      <p>
        Section 2 describes the data, and Section 3 how each source&rsquo;s master was authored and its forecasts
        scored. Section 4 gives the findings across the sources, and Section 5 their limits. Each source has a report of its own, giving its data, how its master was authored, its checklist and
        what it shows.
      </p>

      <h2>The data</h2>
      <Figure table caption="The sources at a glance. Red: report to follow (preliminary results LLM-generated and unverified).">
      <table>
        <thead>
          <tr>
            <th>Source</th><th>Domain</th><th>Kind</th><th>Projects</th><th>Steps</th><th>Agents</th><th>Master from</th>
            <th>Selection</th><th>Tested by</th>
          </tr>
        </thead>
        <tbody>
          <tr><td style={nowrap}>DSLIB IT <Cite id="batselier2015" /></td><td>IT projects</td><td>production</td><td>14</td><td>18</td><td>126</td><td>plans</td><td>read back</td><td>leave-one-out</td></tr>
          <tr><td style={nowrap}>DSLIB housing <Cite id="batselier2015" /></td><td>house building</td><td>production</td><td>16</td><td>36</td><td>none recorded</td><td>plans</td><td>read back</td><td>leave-one-out</td></tr>
          <tr><td style={nowrap}>MIMIC-IV <Cite id={['johnson2024mimic', 'johnson2023mimic']} /></td><td>hospital care</td><td>remediation</td><td>20,775</td><td>7</td><td>3,697</td><td>rules, observed&nbsp;order</td><td>read back</td><td>leave-one-out</td></tr>
          <tr style={toFollow}><td>Moodle (TAWOS) <Cite id="tawosi2022" /></td><td>software issues</td><td>remediation</td><td>16,400</td><td>4</td><td>236</td><td>workflow, observed&nbsp;order</td><td>read back</td><td>half-yearly</td></tr>
          <tr style={toFollow}><td>Loans (BPIC 2012) <Cite id="vandongen2012" /></td><td>loan processing</td><td>remediation</td><td>9,606</td><td>5</td><td>56</td><td>workflow, observed&nbsp;order</td><td>read back</td><td>monthly</td></tr>
          <tr style={toFollow}><td>Courts (SCALES) <Cite id="schwartz2024" /></td><td>federal civil cases</td><td>remediation</td><td>14,958</td><td>10</td><td>5,935</td><td>rules, observed&nbsp;order</td><td>read back</td><td>half-yearly</td></tr>
          <tr style={toFollow}><td>SF buildings (DBI) <Cite id="datasf-permits" /></td><td>building permits</td><td>production</td><td>27,874</td><td>6</td><td>3,730</td><td>rules</td><td>read back</td><td>quarterly</td></tr>
          <tr><td>Machine shop (Levy) <Cite id="levy2014" /></td><td>batch manufacturing</td><td>production</td><td>225</td><td>10</td><td>49</td><td>observed&nbsp;order</td><td>read back</td><td>leave-one-out</td></tr>
          <tr style={toFollow}><td style={nowrap}>Tablets <Cite id="zagar2022" /></td><td>pharmaceutical manufacturing</td><td>production</td><td>936</td><td>2</td><td>none recorded</td><td>rules</td><td>fixed</td><td>quarterly</td></tr>
          <tr style={toFollow}><td style={nowrap}>Mines (MSHA) <Cite id="msha-data" /></td><td>mine safety</td><td>remediation</td><td>36,709</td><td>4</td><td>9,474</td><td>rules</td><td>extended by findings</td><td>quarterly</td></tr>
          <tr style={toFollow}><td style={nowrap}>Mapping (HOT) <Cite id="hot-tasking" /></td><td>mapping</td><td>production</td><td>2,486</td><td>2</td><td>1,063</td><td>workflow</td><td>fixed</td><td>weekly</td></tr>
          <tr style={toFollow}><td>Outbreaks (WAHIS) <Cite id="woah-wahis" /></td><td>outbreak response</td><td>remediation</td><td>10,756</td><td>13</td><td>90</td><td>rules</td><td>read back</td><td>half-yearly</td></tr>
          <tr style={toFollow}><td style={nowrap}>Pickups (LaDe) <Cite id="wu2023lade" /></td><td>parcel pickup</td><td>remediation</td><td>31,391</td><td>1</td><td>162</td><td>workflow</td><td>fixed</td><td>monthly</td></tr>
        </tbody>
      </table>
      </Figure>
      <p>
        Each cut was fixed before any forecast was run on it, and none was chosen by how well it forecasts. In some
        sources the data was cut to keep only work that repeats. No value was filled in or estimated: names were
        matched or grouped, units converted, and timings and attributions derived from recorded values by stated
        rules, as each source&rsquo;s report sets out. Time is forecast as each source records it: elapsed time in
        most, work in the machine shop, and work, waiting and elapsed time apart in Moodle, the loans and the mapping;
        the mines add inspection hours to elapsed days. Each report states which, and what it assumes.
      </p>

      <h2>Method</h2>
      <h3>Authoring the master</h3>
      <p>
        Each source was translated into the model&rsquo;s objects as the paper
        defines them, its master process inferred from what the source records, in one or more of four ways:
      </p>
      <ul>
        <li>
          <strong>The source&rsquo;s workflow.</strong> The steps are those the system the data comes from defines: a
          tracker&rsquo;s statuses, a workflow&rsquo;s work items, a task mapped then validated.
        </li>
        <li>
          <strong>Rules or a reference model.</strong> The steps and their order are reasoned from the rules the work
          follows (civil procedure, a citation&rsquo;s course, control measures, inspection stages) or from a model
          of the domain, and the records fitted to them.
        </li>
        <li>
          <strong>Plans.</strong> The steps and arcs are the activities and links of the projects&rsquo; own
          schedules.
        </li>
        <li>
          <strong>Observed order.</strong> The arcs are the moves between steps that the projects make, as process
          mining derives them.
        </li>
      </ul>
      <p>
        The master specification was built from the steps the projects take: a node for each set of steps the
        projects take or leave together, bound with what is known of a project before it runs as descriptors. Where a
        source left gaps, such as arcs between steps, they were added, reasoned from the domain, so that products pass from each step
        to what the project delivers, as the paper&rsquo;s authoring conventions intend; each derived process is
        then well formed.
      </p>
      <p>
        A project&rsquo;s selection is inferred in one of three ways:
      </p>
      <ul>
        <li><strong>Fixed.</strong> Every project selects the same nodes.</li>
        <li><strong>Read back.</strong> The selection is read from the steps that ran.</li>
        <li>
          <strong>Extended by findings.</strong> Steps are added as findings are made, as an inspection&rsquo;s
          citations add theirs.
        </li>
      </ul>
      <p>
        Apart from these, what is known of a project before it runs is bound on its selection as descriptors,
        in all but DSLIB IT. Only what is known before a project runs is fair to forecast from at its start, as a
        contract&rsquo;s forecast is. A selection read back from the steps that ran states what the project became,
        so a forecast from it knows the project&rsquo;s course in advance, for the model and the baseline alike.
        Tested for MIMIC-IV, taking that knowledge away costs the model more than the baseline (41% against 39%,
        from 34% against 35%).
      </p>

      <h3>Scoring the forecasts</h3>
      <p>
        To assess what the descriptors and each context add to a forecast, each was added alone to a common baseline,
        forecasting each step from its past records, accumulated along the project&rsquo;s process, and scored against
        it on the same projects. The whole-project forecast,
        matched and scaled on the same descriptors and nodes, is the external comparison, a reference class
        forecast; where a project has one step, the two are the same. Forecasts are tested forward in time where the dates are real, each block of projects forecast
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
      <Legend />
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
        The forecasts are calibrated within chance leave-one-out in MIMIC-IV, the houses, the machine shop and DSLIB
        IT, and forward in time in the pickups, the tablets and the mines&rsquo; days; the mines&rsquo; hours run
        cautious. Forward in time, the past holds only the projects already ended, so the long ones are missing from
        it and the rest run over, a little in Moodle and the loans, much in the courts, the outbreaks, the permits
        and the mapping, the whole-project forecast as far off or further; leave-one-out, each is near calibrated.
        Descriptors help where they drive the work (tablet production 3% against the plain median&rsquo;s 53%, the
        machine shop&rsquo;s round grinding 44% against 70%, MIMIC-IV&rsquo;s pre-operative workup 48% against 90%)
        and hurt where they do not, as the loans&rsquo; amount.
      </p>
      <p>
        Context alone helps where it bears on the work or stands for it: MIMIC-IV&rsquo;s caregiver, hour and service
        take the whole stay from 42% to 39%, 40% and 38%, the machine shop&rsquo;s worker from 52% to 50%, and
        Moodle&rsquo;s weekday its integration from 66% to 53%. Added to the descriptors, a context mostly adds
        nothing, as caregivers and workers follow the case; the mines&rsquo; offices (41% to 38% in hours) and the
        hour of a pickup (31% to 29%) add only alongside them, and the courts&rsquo; judges, assigned at random,
        nothing. What combining them gains is set out in each source&rsquo;s report. Criteria on performance admit
        agents who overrun less in nine of the ten sources that name agents.
      </p>
      <h3>Control</h3>
      <Figure table breakable caption="The claims at Control.">
        <Summary datasets={sources} stage="Control" />
      </Figure>
      <p>
        Forecasts updated as steps complete beat the whole project&rsquo;s given the time or cost so far in eight of
        nine sources, in some only late, the machine shop most (32% against 53% after one operation, closer in 82
        orders against 32).
        Against earned value, the model is level on the houses and holds mid-build, where the cost performance index
        carries early overruns forward; on DSLIB IT, forecast from thirteen unlike projects, it is behind at the first
        period (30% against 12%) and level after. Telemetry sharpens the forecast where it counts toward a known end, as the tablet
        press&rsquo;s output against the batch size, and deviations read across a project foreshadow its overrun
        better than a single step&rsquo;s.
      </p>

      <h2>Limits</h2>
      <p>What the sources record limits what they can test.</p>
      <ul>
        <li>
          <strong>Descriptors.</strong> Several sources record attributes that serve as descriptors, but in none are
          they comprehensive.
        </li>
        <li>
          <strong>Confounding.</strong> Contexts follow the case, as where one nurse handles most of one kind of
          case, so their effects are associations, told apart only where assignment is random, as of the
          courts&rsquo; judges.
        </li>
        <li>
          <strong>Steps within a job.</strong> Most sources time the work at one step per job, so none gives a job
          broken into steps as the paper&rsquo;s conventions set out.
        </li>
        <li>
          <strong>Products between jobs.</strong> Few sources record what passes between jobs, so most arcs are
          inferred from the order in which steps occur, or reasoned.
        </li>
        <li>
          <strong>Extension by findings.</strong> Selections deepen during execution, but the finding that drove each
          extension goes unrecorded.
        </li>
        <li>
          <strong>Telemetry.</strong> Some records are made by machine (the tablet press&rsquo;s count, the bedside
          monitors&rsquo; vitals in intensive care), but in no source comprehensively: agents, tools and materials
          are not recorded by tag or sensor as they are used.
        </li>
        <li>
          <strong>Typed-in records.</strong> Many records appear to be typed in after the fact, so their values bunch and
          their order is weak evidence.
        </li>
        <li>
          <strong>Exposure from the start.</strong> In nearly all sources an agent&rsquo;s count of executions
          starts with the data rather than with their first work, and no source records a criterion in force.
        </li>
        <li>
          <strong>Choice against a contract.</strong> Agents self-select in some sources (HOT&rsquo;s volunteers,
          Moodle&rsquo;s developers), but none records a choice made against a contract&rsquo;s forecasts.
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
