import { Cite, Figure } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';

export const machineShop: Source = {
    name: 'Machine shop (Levy)', slug: 'Machine-Shop', doc: 'spd-data-machine-shop',
    checklist: {
      ...built('225', 10),
      ...assigned('Projects are assigned, not chosen.'),
      forecasting: { status: 'tested', error: 52, over: 0.19, na: ['from'], note: 'Wide but calibrated.' },
      descriptors: { status: 'tested', error: 34, over: 0.14, from: 52, note: 'The quantity of Ordered parts carries the gain.' },
      'descriptors-categorical': {
        status: 'tested', error: 48, from: 52,
        note: 'The Part’s type alone; it separates the hours at three steps within similar quantities, but adds nothing beside the quantity (35%).',
      },
      unimodal: { status: 'partial', na: ['error', 'over', 'from'], note: 'At Packing, the second mode goes with the quantity; the weekday adds one back.' },
      materials: none('None recorded.'),
      dependent: none('Projects reject almost no parts.'),
      'context-agent': {
        status: 'tested',
        note: 'At the step, to be run: the agent, as agents specialise, nothing beyond the descriptors on the whole project, read with later steps’ agents in hindsight.',
      },
      'context-tool': { status: 'tested', note: 'At the step, to be run: the tool adds a point on the whole project, read in hindsight.' },
      'context-material': none('None recorded.'),
      'context-hour': { status: 'not shown', note: 'At the step, to be run: the shift adds nothing on the whole project.' },
      'context-load': { status: 'not shown', note: 'At the step, to be run: load adds nothing on the whole project.' },
      'context-weekday': { status: 'not shown', note: 'At the step, to be run: beside the descriptors, worse on the whole project, 35% to 38%.' },
      'exposure-level': none('Three months of records.'),
      pooled: {
        status: 'partial', note: 'At the step, to be run: as the agent alone on the whole project; beside the descriptors, a point (36% to 35%).',
      },
      transfer: { status: 'tested', note: 'A rare Part type forecast from the steps fitted on all types from its first projects, its own catching up by about ten.' },
      'extension-effects': none('No findings recorded.'),
      reissue: { status: 'tested', note: '16% of jobs extended; re-issued, calibrated where the original runs over.' },
      reforecast: { status: 'tested', error: 32, over: 0.17, ref: 53, na: ['from'], note: 'The hours still to come after one step, against the whole project given the hours spent, closer in 82 against 32; calibrated throughout (0.15 to 0.19).' },
      downstream: { status: 'partial', error: 53, from: 60, note: 'At Final inspection, the agent at Turning and milling, 13.6% of its variation; elsewhere nothing.' },
      'progress-outputs': none('No products recorded.'),
      'progress-telemetry': none('Parts are reported by agents, not tools.'),
      deviations: { status: 'tested', note: 'A summed overrun followed by an overrun 78% of the time, a single step’s 45%.' },
      floors: {
        status: 'tested', over: 0.16, na: ['error', 'from'], note: 'Criteria on performance, admitted agents, against the excluded’s 0.22; on exposure, counted from the export only, no gain.',
      },
      contracts: {
        status: 'tested', note: 'Calibrated (0.19 over at r = 0.8).',
      },
      extension: none('No findings recorded.'),
      'job-whole': { status: 'tested', note: 'After the same agent’s step, 0.88 times as long.' },
      thinning: { status: 'partial', error: 61, over: 0.34, from: 33, ref: 58, note: 'From 10 past projects, forecasting 138 against the reference class forecast’s 61 (0.38 over); without it, from all; from 30, 40% against 56%; with 90% of records dropped, the whole project 42%, the reference class forecast none.' },
      'context-spread': {
        status: 'tested', na: ['error', 'over', 'from'], note: 'The agent’s spread persists (+0.66 between halves, against +0.55 for the typical value); the tool’s does not.',
      },
      'context-apart': none('Agents and tools go together.'),
      'along-paths': none('Each project’s route is a chain and its steps rarely overlap, so the path and the sum agree.'),
      'sum-percentiles': { status: 'tested', over: 0.23, na: ['error', 'from', 'ref'], note: 'Accumulated; the steps’ r = 0.8 values summed 1.10 times larger (0.18 over).' },
      correlated: { status: 'tested', error: 32, over: 0.18, from: 35, na: ['ref'], note: 'A fitted correlation (0.53), steps as running together; without it, independent (0.23 over).' },
      interaction: { status: 'partial', na: ['error', 'over', 'from', 'ref'], note: 'Projects with more distinct steps run over more (rank correlation 0.38).' },
      'next-node': { status: 'not shown', note: 'No skill (−0.06), a third of projects with a matching past.' },
      selfselect: none('Projects are assigned.'),
      selection: { status: 'tested', error: 33, over: 0.21, ref: 41, na: ['from'], note: 'With the descriptors, on the 125 projects both forecast; the reference class forecast 0.31 over.' },
      'metric-kind': none('Both metrics are amounts.'),
      'cold-start': none('No plan recorded.'),
      merge: none('Each project’s route is a chain, so no paths meet.'),
    },
    scoring: (
      <p>
        The 155 projects that lie whole within the export are those scored, each forecast from every other
        project&rsquo;s records, leave-one-out, three months being too short for blocks in time; they were also
        forecast by month from earlier projects only. The model is set against the process baseline, the model with neither
        descriptors nor context, each step against the plain median of its past records, and the whole project
        against the reference class forecast on the same descriptors. The typical error and calibration are as the
        coverage report defines them (its Section 3.4).
      </p>
    ),
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, forecast from all agents&rsquo; records in the first half of the dates, is
          calibrated against what its holder did (0.19 over), Quality control&rsquo;s cautious (0.12) and Round
          grinding&rsquo;s optimistic (0.27).
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The process baseline, each step from its past records with neither descriptors nor context, is wide but
          calibrated (52%, 0.19 over at <em>r</em> = 0.8, on the 155 projects scored). The quantity of Ordered parts
          carries the gain (34%, 0.14), scaling the steps whose time grows with the batch: Turning and milling 36%
          against the plain median&rsquo;s 56%, Round grinding 44% against 70%, Lapping 48% against 59%; Flat
          grinding, Laser marking and the checks gain little or nothing. The Part&rsquo;s type adds nothing to the
          whole project once quantity is known (35% with both). The reference class forecast on the same descriptors
          runs over too often (41%, 0.31). Forecast by month from earlier projects only, the model holds (36%, 0.15)
          and the reference class forecast does worse (55%, 0.45). A project&rsquo;s steps tend to run long together
          (a fitted correlation of 0.53): accumulated as running together, the whole project is forecast at 32%
          against 35% as independent, and calibrated (0.18 over at <em>r</em> = 0.8, against 0.23).
        </p>
        <p>
          The contexts are yet to be scored at the step. On the whole project, read with later steps&rsquo; contexts
          in hindsight, the agent takes it from 52% to 50% and the tool to 51%, and the shift adds nothing; beside
          the descriptors, none moves it more than two points, as agents specialise and who did the work says much
          of the Part and quantity the descriptors already carry. An agent&rsquo;s own records help only at Machining
          check and Laser marking, for some agents.
        </p>
        <p>
          Criteria on performance admit agents who overrun less (0.16 over at <em>r</em> = 0.8, against 0.22 for
          those excluded). With exposure counted only from the export&rsquo;s first day, a criterion of 20 records
          makes the contracts no better (44% against 38%). A rare Part type is forecast from the steps fitted on all
          types from its first projects, its own catching up by about ten.
        </p>
      </>
      ),
      Control: (
        <p>
          During progress, the hours still to come after one to six steps are forecast at 32% to 38%, against 53%
          to 93% for the whole project given the hours spent, calibrated (0.15 to 0.19), and closer in 82 projects
          against 32 after one step and 58 against 2 after six. The projects take 31 distinct processes, so which
          steps remain says much of what is left. Pooling each step across every route, rather than the same route
          only, keeps the forecast calibrated (0.14 to 0.22 over, against 0.18 to 0.31) and forecasts 18 projects
          the same route cannot. With half a project done, a summed overrun is followed by a final overrun 78% of the
          time, a single step&rsquo;s 45%. The project&rsquo;s record so far, over, under or on its forecasts, adds
          nothing as a context for the steps still to do (33% against 33%, its placebo 35%). Where a
          project&rsquo;s Finishing grows after its job has begun, in 140 of 878 jobs, the contract offered when the
          job began runs over 75% of the time at <em>r</em> = 0.8, and the contract re-issued from the grown
          selection 24%, near the 20% it allows. The agent at Turning and milling bears on Final inspection (60% to
          53%, 13.6% of its variation), the one place where the time depends on another agent&rsquo;s work.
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
        machining. The machine was removed from each activity&rsquo;s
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
        once. There are 9,086 records, one per report and metric, 49 workers as agents and 27 tools (26 machines
        and the oven).
      </p>
    ),
    gaps: ['G1', 'G3', 'G4', 'G6', 'G7', 'G8'],
    wanted: (
      <Figure table caption="Examples of key descriptors (G1) the reports do not record, each known when an order is placed, with the node it would be bound to and the steps it would inform.">
        <table>
          <thead>
            <tr><th>Descriptor</th><th>Kind</th><th>Node</th><th>Steps it would inform</th></tr>
          </thead>
          <tbody>
            <tr><td>Part diameter and length</td><td>numerical</td><td>Part</td><td>Turning and milling, Round grinding</td></tr>
            <tr><td>Tolerance</td><td>numerical</td><td>Part</td><td>Flat grinding, Lapping, Round grinding, Final inspection</td></tr>
            <tr><td>Faces to grind or lap</td><td>numerical</td><td>Flat-ground faces</td><td>Flat grinding, Lapping</td></tr>
            <tr><td>Surface finish required</td><td>numerical</td><td>Lapped faces</td><td>Lapping, Final inspection</td></tr>
            <tr><td>Material</td><td>categorical</td><td>Part</td><td>Turning and milling, Stress relief and nitration</td></tr>
          </tbody>
        </table>
      </Figure>
    ),
    quality: (
      <p>
        Reports carry their start and completion to the minute, and their hours do not bunch on round numbers. Of a
        worker&rsquo;s reports, 49% overlap another of their own, nearly all on another order, as where a machine
        holds two orders or a worker minds two machines. Reports nested or repeated on one order and activity count
        1.5% of the hours twice; merging them left the forecasts unchanged.
      </p>
    ),
    authoring: {
      process: (
        <p>
          The master process was taken from the order the records take (M4, as the coverage report labels it): 10
          steps, the operations, in 7 jobs (Machining, Quality control, Heat treatment, Finishing, Round grinding,
          Fixes and Packing), each what one agent does for a project, with hours and rejected parts as metrics. All 35
          arcs were reasoned, as the source records which operations an order took, not what each needed. The time
          orders spend waiting between operations was left out.
        </p>
      ),
      specification: (
        <p>
          The specification was taken as what a work order specifies: the Ordered parts, with their quantity,
          necessitating Final inspection and Packing; the Part, its type a categorical descriptor (13 types); the
          Part&rsquo;s features, each necessitating the steps that make it, the Machined form (Turning and milling and
          Machining check), Laser marking, Flat-ground faces, Hardening, Lapped faces and Round-ground diameters; and a
          Revision, necessitating Fixes and changes. The source records the operations, not the features, so each
          project&rsquo;s selection was read back from the steps it reached (S2): 31 distinct selections, deriving 31
          distinct processes.
        </p>
      ),
      choices: (
        <>
          <p>
            Quality control holds Machining check and Final inspection (the same agent in 95% of projects with both),
            Finishing holds Laser marking, Flat grinding and Lapping, and each other step is its own job. Setup and
            production were kept in one step, setup being a fixed part of its hours and production growing with the
            quantity.
          </p>
          <p>
            The arcs were reasoned from how the work depends and the order the records mostly take: Turning and
            milling, Machining check, Stress relief and nitration, Finishing&rsquo;s Laser marking, Flat grinding and
            Lapping in turn, Round grinding, Fixes and changes, Final inspection and Packing. Within a job, each step
            passes its product to the next. The forecasts rest on one of these arcs, Final inspection to Packing:
            dropped, Packing runs beside the inspection, and the whole project is forecast at 92% against 35% as
            built. Each of the other 25, dropped alone, moves it two points or less.
          </p>
        </>
      ),
      records: (
        <p>
          In 103 of the 209 projects with two or more steps, a step began before one the process puts ahead of it (191
          of 2,317 pairs, 8%, by start time; by day, 99, with 329 more begun the same day), most of them Laser marking
          against the grinding (17 projects each against Flat grinding and Round grinding, many the same day) and Laser
          marking before Final inspection (9 projects, against 118 in order).
        </p>
      ),
    },
};
