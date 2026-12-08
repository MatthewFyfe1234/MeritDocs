import { Cite, Figure } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';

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
      contracts: { status: 'tested', note: 'Near calibrated (0.24 over at r = 0.8); from the eligible agents’ records the same (47% either way).' },
      'job-whole': none('The steps after Inspect name no agent, or the operator alone.'),
      allocation: none('The top pick did 5 of 18,272 jobs scored.'),
      forecasting: { status: 'tested', error: 16, over: 0.24, na: ['from', 'ref'], note: 'Days, calibrated forward in time; the reference class forecast is run on the descriptors (Against reference class forecasting).' },
      thinning: { status: 'partial', error: 17, over: 0.39, from: 16, ref: 29, note: 'The first quarter, from 1,211 past inspections, the reference class forecast 0.69 over; without it, every quarter; with more history the reference class forecast level or ahead.' },
      selection: {
        status: 'not shown', error: 16, over: 0.21, ref: 15, na: ['from'],
        note: 'The reference class forecast a point ahead but over too often (0.30); an inspection’s days are mostly its assessment and final order, which follow a set course.',
      },
      'metric-kind': none('Both metrics are amounts.'),
      descriptors: { status: 'partial', error: 41, over: 0.05, from: 49, ref: 37, note: 'Inspection hours, too high; the days level (16% either way).' },
      'descriptors-categorical': {
        status: 'not shown', error: 19, over: 0.23, from: 17, na: ['ref'],
        note: 'What each violation records of what must be put right adds nothing to the days, the count of violations carrying it.',
      },
      materials: none('None recorded.'),
      dependent: none('None recorded.'),
      transfer: { status: 'partial', error: 41, over: 0.47, from: 50, ref: 47, note: 'Coal with 10 of its own, from the other commodities’ steps against its own, but running short; its own catch up by 100. Metal and nonmetal ahead from the others, calibrated (0.12-0.15).' },
      merge: none('No step is fed by more than one path.'),
      correlated: { status: 'partial', over: 0.27, na: ['error', 'from', 'ref'], note: 'Assessment jobs run over as unrelated (0.30) and as running together (0.27).' },
      interaction: { status: 'partial', na: ['error', 'over', 'from', 'ref'], note: 'Inspections with more distinct steps run over more (0.34).' },
      'context-agent': {
        status: 'partial', error: 38, over: 0.08, from: 41,
        note: 'The office, on the hours beside the descriptors; days 14% against 16% forward, level leave-one-out.',
      },
      'context-tool': none('Not recorded.'),
      'context-material': none('Not recorded.'),
      'context-hour': none('Inspections are dated, not timed.'),
      'context-load': { status: 'not shown', error: 17, over: 0.22, from: 16, note: 'Other inspections open at the step, the whole inspection; the last 90 days only 19%.' },
      'context-month': { status: 'not shown', error: 17, from: 17, na: ['over'], note: 'Leave-one-out, the whole inspection; 1.0% of the days within an office’s own inspections.' },
      'context-deadline': { status: 'not shown', na: ['error', 'from'], over: 0.20, note: 'The abatement deadline at Abate: 1.5 days typical error with it and without, both calibrated.' },
      'context-spread': { status: 'tested', na: ['error', 'over', 'from'], note: 'The month’s spread persists (0.74).' },
      'context-apart': {
        status: 'tested', na: ['error', 'over', 'from'], note: 'Within the week and kind of inspection, offices differ stably (+0.85 across halves on 80, beyond every shuffle).',
      },
      'exposure-level': { status: 'not shown', na: ['error', 'over', 'from'], note: 'Offices level with experience (+0.0% per doubling, −0.8% to +1.0%).' },
      pooled: { status: 'tested', error: 31, over: 0.21, from: 36, note: 'Hours, offices with 100 or more past records: their own mixed with everyone’s, against everyone’s; 31-38% against 33-59% at every level of experience, most with fewest records.' },
      'cold-start': none('No plan or given forecast.'),
      unimodal: { status: 'partial', na: ['error', 'over', 'from'], note: 'Final order’s second mode, the contested inspections, a contest filed during the step.' },
      floors: {
        status: 'tested', over: 0.12, na: ['error', 'from'],
        note: 'On the level, admitted offices 0.12 over against 0.52, against like inspections too (0.16 against 0.27); on performance with its risk, admitted offices fewer overruns, beyond each of 50 placebos and resampling agents; on experience, mostly the kind of inspection.',
      },
      reforecast: {
        status: 'tested', error: 13, over: 0.23, ref: 15, na: ['from'],
        note: 'Level after one step (173 against 151), ahead from the second (14% against 17%), better calibrated throughout. Against the remaining steps forecast whole, ahead after two, level after three.',
      },
      downstream: {
        status: 'partial', na: ['error', 'over', 'from'],
        note: 'The inspecting office’s citations add about 5 days each to the later steps; not tested as a context in their forecasts.',
      },
      'progress-outputs': none('No products recorded.'),
      'progress-telemetry': none('None recorded.'),
      extension: { status: 'tested', note: 'Violations cited add the jobs that put them right.' },
      reissue: none('Of 1,240 jobs begun, the grown selection changed none’s steps.'),
      'next-node': { status: 'partial', note: 'Brier skill 0.12 with the descriptors.' },
      'extension-effects': { status: 'tested', note: 'Offices cite 2.1 to 19.4 violations per inspection of like mines, each about 5 days more downstream.' },
      deviations: { status: 'not shown', note: 'At half-way, neither flag foretells the steps still to come running over (26% against 25%).' },
    },
    scoring: (
      <p>
        The inspections are scored forward in time, by quarter of the inspection&rsquo;s start in 2017 and 2018, each
        forecast from the records ended before its quarter, the first quarter history only; 72 inspections a quarter
        were drawn, 500 in all. The model is set against the process baseline, each step against the plain median of
        its past records, and the whole inspection against the reference class forecast, from past inspections&rsquo;
        totals on the same descriptors. Days are the metric unless hours are named; hours are logged at Inspect only.
        The typical error and calibration are as the coverage report defines them (its Section 3.3).
      </p>
    ),
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, forecast from the records before its quarter, is near calibrated against what was
          done (0.24 over at <em>r</em> = 0.8), and from the eligible agents&rsquo; records alone the same (47% either
          way, on 73 jobs). The trace&rsquo;s top pick did 5 of the 18,272 jobs scored, too few to test allocation.
          Offices are assigned their mines, so self-selection cannot be tested.
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The process baseline, each step from its past records with neither descriptors nor context, is calibrated
          for days (16%, 0.24 over at <em>r</em> = 0.8, on the 500 inspections scored); with the descriptors the
          model is as accurate and a little better calibrated (16%, 0.21). The reference class forecast on the same
          descriptors is a point ahead (15%) but runs over too often (0.30). An inspection&rsquo;s days are mostly its
          assessment and final order, which follow a set course, so the steps have little to add on the whole: at
          Inspect the model is 42% against the plain median&rsquo;s 50%, at Assess and Final order level (20% against
          19%, 19% against 20%), and most abatements are done during the inspection and forecast at zero.
          Leave-one-out, the whole inspection from past totals is 21% and from its steps 17%, both 15% to 17% with the
          descriptors. The steps lead with 30 past inspections and fall behind with all.
        </p>
        <p>
          Inspection hours are forecast at 41% against the reference class forecast&rsquo;s 37%, and too high: the
          model&rsquo;s median is above the actual for 73% of inspections, 0.05 over at <em>r</em> = 0.8. The large
          mines&rsquo; wide spread lifts the small mines&rsquo; forecasts (12 hours forecast against 8 under two
          employees), and a fit on the logarithms did not help. The descriptors carry the hours (49% to 41%), not the
          days. What each violation records of what must be put right, the standard cited, its gravity, the negligence
          and the citation&rsquo;s type, adds nothing to the days (16% to 19% against 17%), the count of violations
          already carrying it.
        </p>
        <p>
          The inspecting office improves the hours only beside the descriptors (41% to 38%), as offices and
          commodities are both regional (Cramer&rsquo;s V 0.57 to 0.60); for days it partly stands in for the
          descriptors (14% against 16% forward, level leave-one-out). Mixed with everyone&rsquo;s, an office&rsquo;s
          own inspections cut the hours&rsquo; error at every level of experience (31% to 38% against 33% to 59%
          pooled), most where it has fewest (38% against 59% under five). Within one week and kind of inspection,
          offices differ stably: 8.9% of the variation lies between them, and their order holds across the halves of
          the dates (+0.85 on 80 offices, none of 200 shuffles as high). They do not get quicker with experience
          (+0.0% per doubling, &minus;0.8% to +1.0%, 89 offices). The load, the last 90 days only, the month and the
          abatement deadline the inspector set add nothing; the month&rsquo;s spread persists (0.74 between halves).
        </p>
        <p>
          A criterion on an office&rsquo;s <em>r</em> = 0.8 value admits offices that overrun less (+0.44 in
          overruns), beyond each of 50 placebos admitting as many at random, the interval resampling offices +0.32 to
          +0.55. A criterion on the typical value holds against like inspections too (0.16 over against 0.27); a
          criterion on experience, against like inspections, mostly picks the kind of inspection (0.99 against 1.09
          times the step&rsquo;s median). A commodity with few inspections of its own is forecast better from the
          others&rsquo; steps (coal with 10 of its own: 41% against 50%), though for coal running short (0.47 over at{' '}
          <em>r</em> = 0.8, metal and nonmetal 0.12 to 0.15), its own catching up by 100. Final order&rsquo;s spread has a second
          mode, about 210 days against 45: the contested inspections, which as context remove it, but a contest is
          filed during the step, so this explains the mode rather than forecasting it. Assessment jobs run long more
          than adding their steps allows, as unrelated (0.30 over) or as running together (0.27).
        </p>
      </>
      ),
      Control: (
        <p>
          During progress, forward in time, the days still to come after one step are level with the whole inspection
          given the days spent (13% against 15%, closer in 173 against 151, p 0.24), ahead after two (14% against 17%,
          200 against 124, p &lt; 0.001) and well ahead after three (18% against 28%), better calibrated throughout
          (0.23 to 0.29 over, against 0.35 to 0.36). Against the remaining steps forecast whole, the model is ahead
          after two (184 against 140, p 0.02) and level after three. Violations extend the selection with the jobs
          that put them right, and offices differ in what they cite: for like mines, the quarter of offices citing
          least 2.1 violations an inspection and the quarter citing most 19.4 (8.7% of the variation, beyond every
          shuffle, +0.85 between halves), each violation going with about 5 days more downstream. The grown selection
          changed no job&rsquo;s steps once begun, a violation adding whole jobs not yet begun, so re-issue cannot be
          tested. The next node is forecast with little skill (Brier skill 0.12 with the descriptors). Deviations give
          no warning: with half an inspection&rsquo;s steps done, the steps still to come run over their own forecast
          at <em>r</em> = 0.8 after a flag 26% of the time, against 25%.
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
        process run the same way across thousands of mines and about a hundred offices, whose findings extend the work.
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
    limits: ['L1', 'L3'],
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
          The specification was taken as the inspection, with its mine&rsquo;s type and commodity (categorical) and its
          employees and active sections (numerical), and a violation for each one cited, whether significant and
          substantial, necessitating Abate, Assess and Final order. Violations are added as they are cited (S2), so an
          inspection without any derives Inspect alone and one with violations all four steps: two distinct processes,
          the selections differing in their violations. What each violation records of what must be put right was
          added later and tested apart, the forecasts reading the descriptors bound before.
        </p>
      ),
      choices: (
        <p>
          A project&rsquo;s later steps run to its last violation, so one slow violation sets the step&rsquo;s time,
          each violation&rsquo;s own steps not being modelled. The office, not the inspector, is recorded, so the
          agents at Inspect are offices. Violations are cited during the inspection, so binding them before it is a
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
