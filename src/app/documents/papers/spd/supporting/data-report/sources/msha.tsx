import { Cite, Figure } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';
import processImage from '../sourceimages/msha-process.png';

export const msha: Source = {
    name: 'Mine inspections (MSHA)', slug: 'MSHA', doc: 'spd-data-msha',
    unverified: true,
    checklist: {
      ...built('36,709', 4),
      derivation: {
        status: 'tested',
        note: 'An inspection with violations derives Abate, Assess and Final order; without, Inspect alone.',
      },
      ...assigned('Offices are assigned their mines.'),
      selfselect: none('Offices are assigned their mines.'),
      contracts: { status: 'tested', note: 'Near calibrated (0.23 over at r = 0.8); from the eligible agents’ records the same, on 527 jobs.' },
      'job-whole': none('The steps after Inspect name no agent, or the operator alone.'),
      allocation: { status: 'partial', note: 'The top pick did 22 of 1,500 jobs scored, within like cases 0.77 times the others (resampling agents 0.69 to 0.99), but 6 of 50 placebos as quick, and an association.' },
      forecasting: { status: 'tested', error: 16, over: 0.24, note: 'Days, calibrated forward in time; the reference class forecast is run on the descriptors (Against reference class forecasting).' },
      thinning: { status: 'partial', error: 17, over: 0.39, note: 'The first quarter, from 1,211 past inspections, the reference class forecast 29%, 0.69 over; every quarter, 16%; with more history the reference class forecast level or ahead.' },
      selection: {
        status: 'partial', error: 14, over: 0.23,
        note: 'Forward in time, with the steps still running counted in both, a little ahead of the reference class forecast (17%, closer in 263 against 220), which runs over too often (0.30); read at filing, far short (the reference class forecast 34%), the steps after the inspection added as violations are cited; re-forecast as they are added, ahead from the first step (closer in 182 against 144); an inspection’s days are mostly its assessment and final order, which follow a set course.',
      },
      'metric-kind': none('Both metrics are amounts.'),
      descriptors: { status: 'partial', error: 41, over: 0.05, note: 'Inspection hours, against 49% without them, the forecasts too high; the days level (16% either way). Reference class forecast 37%.' },
      'descriptors-categorical': {
        status: 'not shown', error: 19, over: 0.23,
        note: 'What each violation records of what must be put right adds nothing to the days (17% without it), the count of violations carrying it.',
      },
      materials: none('None recorded.'),
      dependent: none('None recorded.'),
      transfer: { status: 'partial', error: 41, over: 0.47, note: 'Coal with 10 of its own, from the other commodities’ steps against its own (50%), but running short; its own catch up by 100. Metal and nonmetal ahead from the others, calibrated (0.12-0.15). Reference class forecast 47%.' },
      merge: none('No step is fed by more than one path.'),
      correlated: { status: 'not shown', over: 0.23, na: ['error'], note: 'Assessment jobs near calibrated as unrelated (0.25) and as running together (0.23).' },
      interaction: { status: 'partial', na: ['error', 'over'], note: 'The quarter of inspections with most distinct steps runs over more (0.37 at r = 0.8).' },
      'context-agent': {
        status: 'partial', error: 38, over: 0.08,
        note: 'The office, on the hours beside the descriptors, against 41% without it; days 14% against 16% forward, level leave-one-out.',
      },
      'context-tool': none('Not recorded.'),
      'context-material': none('Not recorded.'),
      'context-hour': none('Inspections are dated, not timed.'),
      'context-load': { status: 'not shown', error: 15, over: 0.26, note: 'Other inspections open at the step, the whole inspection, against 16% (0.21 over) without it; the last 90 days only 17%.' },
      'context-month': { status: 'not shown', error: 17, na: ['over'], note: 'Leave-one-out, the whole inspection, the same without it; 1.0% of the days within an office’s own inspections.' },
      'context-deadline': { status: 'not shown', na: ['error'], over: 0.20, note: 'The abatement deadline at Abate: 1.5 days typical error with it and without, both calibrated.' },
      'context-spread': { status: 'tested', na: ['error', 'over'], note: 'On hours, the month’s spread persists (+0.53).' },
      'context-apart': {
        status: 'tested', na: ['error', 'over'], note: 'Within the week and kind of inspection, offices differ stably (+0.82 across halves on 80, beyond every shuffle).',
      },
      'exposure-level': { status: 'not shown', na: ['error', 'over'], note: 'Offices level with experience (+0.2% per doubling, −0.5% to +1.0%).' },
      pooled: { status: 'partial', error: 29, over: 0.19, note: 'Hours, an office’s own records mixed with everyone’s (k = 20), against everyone’s, 33%, over all its records; most with fewest records (38% against 59% under five).' },
      'cold-start': none('No plan or given forecast.'),
      unimodal: { status: 'partial', na: ['error', 'over'], note: 'Final order’s second mode, the contested inspections, a contest filed during the step.' },
      floors: {
        status: 'partial', over: 0.13, na: ['error'],
        note: 'On performance with its risk, admitted offices, against the excluded’s 0.27, beyond each of 50 placebos and resampling agents; on the typical value likewise; on experience, no gain. Against forecasts that know the office, level (0.24 against 0.23).',
      },
      reforecast: {
        status: 'tested', error: 13, over: 0.23,
        note: 'Level after one step (171 against 153), ahead from the second (14% against 17%), better calibrated throughout. Against the remaining steps forecast whole, ahead after two, level after three. Reference class forecast 15%.',
      },
      downstream: {
        status: 'partial', na: ['error', 'over'],
        note: 'The inspecting office’s citations add about 5 days each to the later steps; not tested as a context in their forecasts.',
      },
      'progress-outputs': none('No products recorded.'),
      'progress-telemetry': none('None recorded.'),
      extension: { status: 'tested', note: 'Violations cited add the jobs that put them right.' },
      reissue: { status: 'partial', note: 'Of 1,240 jobs begun, Inspect’s outputs grew with the violations cited in 298; re-issued, 0.28 over at r = 0.8 where the original runs over 0.53, closer in 237.' },
      'next-node': { status: 'partial', note: 'Brier skill 0.12 with the descriptors.' },
      'extension-effects': { status: 'tested', note: 'Offices cite 2.1 to 19.4 violations per inspection of like mines, each about 5 days more downstream.' },
      deviations: { status: 'not shown', note: 'At half-way, neither flag foretells the steps still to come running over (27% against 25%).' },
    },
    appendix: (
      <>
        <h2>Appendix A: The master process</h2>
        <Figure caption="The master process: each step in its job's lane, the products passed between steps named on the arcs; solid arcs within a job, dashed between jobs, recorded in colour, reasoned in grey.">
          <img src={processImage} alt="The mines' master process" style={{ width: '100%', height: 'auto' }} />
        </Figure>
      </>
    ),
    metric: 'Days',
    scoring: (
      <p>
        The inspections are scored forward in time, by quarter of the inspection&rsquo;s start in 2017 and 2018, each
        forecast from the records ended before its quarter, the first quarter history only; 72 inspections a quarter
        were drawn, 500 in all. The reference class forecast matches past inspections on the same descriptors as the
        model. Days are the metric unless hours are named; hours are logged at Inspect only.
      </p>
    ),
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, forecast from the records before its quarter, is near calibrated against what was
          done, and from the eligible agents&rsquo; records alone the same. The trace&rsquo;s top pick is quicker
          than the others within like cases, but picks drawn at random are sometimes as quick, and the trace did not
          choose who took the work, so it is at most an association.
          Offices are assigned their mines, so self-selection cannot be tested.
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The process baseline is calibrated for days; with the descriptors the model is as accurate and a little
          better calibrated (0.21 over). With the inspections still running counted in both, the model is a little
          ahead of the reference class forecast on the same descriptors, which runs over too often. This reads each inspection&rsquo;s
          selection as it ended. As it stood at filing, mostly the inspection alone, the model falls far short, the
          later steps added as violations are cited; re-forecast as they are added, it is ahead from the first step.
          An inspection&rsquo;s days are mostly its
          assessment and final order, which follow a set course, so the steps have little to add on the whole: at
          Inspect the model is 42% against the plain median&rsquo;s 50%, at Assess and Final order level (20% against
          19%, 19% against 20%), and most abatements are done during the inspection and forecast at zero.
          Leave-one-out, the whole inspection from past totals is 21% and from its steps 17%, with the descriptors 15% and
          14%. Forward in time, the steps lead with 30 past inspections and fall behind with all.
        </p>
        <p>
          Inspection hours are forecast a little behind the reference class forecast, and too high: the
          model&rsquo;s median is above the actual for 73% of inspections. The large
          mines&rsquo; wide spread lifts the small mines&rsquo; forecasts (12 hours forecast against 8 under two
          employees), and a fit on the logarithms did not help. The descriptors carry the hours, not the days. What
          each violation records of what must be put right, the standard cited, its gravity, the negligence and the
          citation&rsquo;s type, adds nothing to the days, the count of violations
          already carrying it.
        </p>
        <p>
          The inspecting office improves the hours only beside the descriptors, as offices and commodities are both
          regional (Cramer&rsquo;s V 0.57 to 0.60); for days it partly stands in for the descriptors. Mixed with
          everyone&rsquo;s, an office&rsquo;s own inspections cut the hours&rsquo; error a little, most where it has
          fewest. Within one week and kind of inspection, offices differ stably: 12.3% of the variation lies between
          them, and their order holds across the halves of the dates. They do not get quicker with experience. The
          load, the last 90 days only, the month and the abatement deadline the inspector set add nothing; the
          month&rsquo;s spread persists.
        </p>
        <p>
          A criterion on an office&rsquo;s <em>r</em> = 0.8 value admits offices that overrun the model&rsquo;s
          forecast less, the forecast already reading the kind of inspection, beyond each of 50 placebos admitting as
          many at random, the interval resampling offices +0.10 to +0.18, though against forecasts that know the
          office the gap goes. A criterion on
          the typical value does the same; a
          criterion on experience gains nothing (0.99 against 1.02 times the forecast). A commodity with few inspections of its own is forecast better from the
          others&rsquo; steps, though for coal running short, until its own records catch up. Final order&rsquo;s spread has a second
          mode, about 210 days against 45: the contested inspections, which as context remove it, but a contest is
          filed during the step, so this explains the mode rather than forecasting it. Assessment jobs are near
          calibrated, as unrelated or as running together.
        </p>
      </>
      ),
      Control: (
        <p>
          During progress, forward in time, the days still to come after one step are level with the whole inspection
          given the days spent (p 0.35), ahead after two (closer in 200 against 124, p &lt; 0.001) and well ahead after three (18% against 28%), better calibrated throughout
          (0.23 to 0.29 over, against 0.35 to 0.36). Against the remaining steps forecast whole, the model is ahead
          after two (187 against 137, p 0.006) and level after three. Violations extend the selection with the jobs
          that put them right, and offices differ in what they cite for like mines (8.7% of the variation, beyond
          every shuffle, +0.85 between halves), each violation going with more days downstream. A violation adds
          whole jobs not yet begun, and grows the outputs of Inspect, already under way: the contract offered when
          Inspect began then runs over far too often, and the contract re-issued from the grown selection is closer.
          The next node is forecast with little skill. Deviations give no warning.
        </p>
      ),
    },
    modes: ['reasoned', 'found', 'before'],
    source: (
      <p>
        MSHA&rsquo;s Open Government Data sets <Cite id="msha-data" /> hold the US Mine Safety and Health
        Administration&rsquo;s inspections, the violations cited in them, their assessments, the mines and the
        mines&rsquo; quarterly employment. The projects are the regular safety and health inspections of US mines begun
        in 2017 and 2018, 36,709 kept: each an inspection by a field office, then, for each violation it cites, the
        operator&rsquo;s abatement, the penalty&rsquo;s assessment and the final order. The source was chosen as a
        process run the same way across thousands of mines and about 100 offices, whose findings extend the work.
      </p>
    ),
    preparation: (
      <p>
        The cut, fixed before any forecast was run, is the regular safety and health inspections (activity E01), the
        kind every mine receives on a schedule, begun in 2017 and 2018, years late enough for their violations to have
        run through to a final order. An inspection is kept with its start, end, logged hours, mine and the
        mine&rsquo;s employees the quarter before, and all its violations terminated, billed and made final; 1,086
        with a violation not through and 1,536 with no employees recorded were left out. Each inspection gives one
        record per metric at each step it reached. Inspect&rsquo;s days run from the inspection&rsquo;s start to its
        end, plus a day, and its hours are those all its inspectors logged, attributed to the inspecting office. Each
        later step&rsquo;s days run from the inspection&rsquo;s end to its last violation&rsquo;s date: Abate to the
        last termination, attributed to the operator cited; Assess to the last bill; Final order from the bill to the
        last final order. An abatement done by the inspection&rsquo;s end counts zero days, as most are (107,533
        violations, against 39,588 abated after). The days measure elapsed time, not work. The 9,474 agents are the
        field offices and the operators cited, organisations rather than people; the assessment steps name none.
      </p>
    ),
    gaps: ['G1', 'G2', 'G3', 'G4', 'G5', 'G6', 'G8'],
    limits: ['L1'],
    wanted: (
      <Figure table caption="Examples of key descriptors (G1) the build does not bind, each known before the inspection, with the node it would be bound to and the steps it would inform.">
        <table>
          <thead>
            <tr><th>Descriptor</th><th>Kind</th><th>Node</th><th>Steps it would inform</th></tr>
          </thead>
          <tbody>
            <tr><td>Violations at the mine&rsquo;s last inspection</td><td>numerical</td><td>Inspection</td><td>Inspect, Abate, Assess</td></tr>
            <tr><td>Inspectors assigned</td><td>numerical</td><td>Inspection</td><td>Inspect</td></tr>
            <tr><td>Production in the quarter before</td><td>numerical</td><td>Inspection</td><td>Inspect</td></tr>
            <tr><td>Extent of the workings</td><td>numerical</td><td>Inspection</td><td>Inspect</td></tr>
            <tr><td>Operator&rsquo;s past contests</td><td>numerical</td><td>Violation</td><td>Final order</td></tr>
          </tbody>
        </table>
      </Figure>
    ),
    quality: (
      <p>
        Dates are entered by MSHA&rsquo;s staff, by day. Days bunch on multiples of five (33% against 20% by chance),
        the abatement deadlines inspectors set. The employees are the quarter before&rsquo;s, averaged over the
        mine&rsquo;s subunits. Only finished work is kept, every violation through to a final order, so the latest
        inspections lean to the quick ones.
      </p>
    ),
    authoring: {
      process: (
        <p>
          The master process was reasoned from the rules the work follows (M2, as the coverage report labels it): 4
          steps in 3 jobs, Inspect (the inspecting office), Abate violations (the operator), and Assess penalties and
          Final order (Assessments), with days as the metric and hours at Inspect. All 7 arcs were reasoned: the
          citations pass from Inspect to Abate and Assess, and the proposed assessment to Final order.
        </p>
      ),
      specification: (
        <p>
          The source records no specification, so one was taken as the inspection, with its mine&rsquo;s type and commodity (categorical) and its
          employees and active sections (numerical), and a violation for each one cited, whether significant and
          substantial, necessitating Abate, Assess and Final order. Violations are added as they are cited (S2), so an
          inspection without any derives Inspect alone and one with violations all four steps: two distinct processes,
          the selections differing in their violations. What each violation records of what must be put right is tested
          apart, the forecasts reading only the descriptors above.
        </p>
      ),
      choices: (
        <p>
          A project&rsquo;s later steps run to its last violation, so one slow violation sets the step&rsquo;s time,
          each violation&rsquo;s own steps not being modelled. The office, not the inspector, is recorded, so the
          agents at the Inspect step are offices. Violations are cited during the inspection, so binding them before it is a
          stretch for its hours, though not for the steps after it.
        </p>
      ),
      records: (
        <p>
          In 296 of the 26,645 inspections with violations (1.1%), a final order is dated before the assessment that
          feeds it, against 26,323 in order and 26 the same day; no other pair runs against the process.
        </p>
      ),
    },
};
