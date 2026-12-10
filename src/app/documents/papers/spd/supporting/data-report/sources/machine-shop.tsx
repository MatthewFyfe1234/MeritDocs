import { Cite, Figure } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';
import processImage from '../sourceimages/levy-process.png';

export const machineShop: Source = {
    name: 'Machine shop (Levy)', slug: 'Machine-Shop', doc: 'spd-data-machine-shop',
    checklist: {
      ...built('225', 10),
      derivation: { status: 'tested', note: 'In the 155 projects that lie whole within the export, the selection derives the steps recorded; the other 70 are cut off by it. The specification is built from the records.' },
      ...assigned('Projects are assigned, not chosen.'),
      forecasting: { status: 'tested', error: 52, over: 0.19, note: 'Wide but calibrated; the reference class forecast is run on the descriptors (Against reference class forecasting).' },
      descriptors: { status: 'tested', error: 34, over: 0.21, note: 'The quantity of Ordered parts carries the gain, against the baseline’s 52%.' },
      'descriptors-categorical': {
        status: 'tested', error: 48, over: 0.21,
        note: 'The Part’s type alone, against the baseline’s 52%; it separates the hours at three steps within similar quantities, but adds nothing beside the quantity (35%). Reference class forecast 63%.',
      },
      unimodal: { status: 'partial', na: ['error', 'over'], note: 'At Packing, the second mode goes with the quantity; the weekday adds one back.' },
      materials: none('None recorded.'),
      dependent: none('Projects reject almost no parts.'),
      'context-agent': {
        status: 'partial', error: 61, over: 0.30,
        note: 'At the step, against 63% without it: two points better at Flat grinding only; elsewhere worse, the Final inspection 64% to 74%.',
      },
      'context-tool': { status: 'not shown', error: 42, over: 0.33, note: 'At Turning and milling, against 36% without it; the machine helps at no step; machines 4 and 5 alike within like orders.' },
      'context-material': none('None recorded.'),
      'context-hour': { status: 'not shown', error: 55, over: 0.23, note: 'The shift at the Machining check, over all the orders, against 63% without it; in one half only (56% against 61%), level in the other; elsewhere nothing.' },
      'context-load': { status: 'not shown', error: 52, over: 0.27, note: 'At Turning and milling, against 36% without it; load helps at no step.' },
      'context-weekday': { status: 'partial', error: 8, over: 0.21, note: 'At Packing, against 10% without it; elsewhere nothing.' },
      'exposure-level': { status: 'partial', na: ['error', 'over'], note: 'Final inspection 12.5% quicker per doubling of a worker’s own records, but on 4 workers, Laser marking on 2; the other steps too few; three months of records.' },
      pooled: {
        status: 'partial', error: 34, over: 0.24, note: 'The whole project, the worker’s own records mixed with everyone’s, beside the descriptors, against 35% from everyone’s alone; without them 52% to 49%.',
      },
      transfer: { status: 'tested', error: 61, over: 0.46, note: 'The Cable Head with 2 of its own projects, from the steps fitted on all types, against 69% from its own; the Ballnut 24% against 41%; its own catching up by about 10. Reference class forecast 69%.' },
      'extension-effects': none('No findings recorded.'),
      reissue: { status: 'tested', note: 'Finishing extended in 17% of jobs; re-issued, 0.22 over at r = 0.8 where the original runs over 0.69.' },
      reforecast: { status: 'tested', error: 34, over: 0.16, note: 'The hours still to come after one step, against the whole project given the hours spent, closer in 92 against 33; calibrated throughout (0.15 to 0.22). Against the remaining steps forecast whole, level after one step, ahead from the second. Reference class forecast 56%.' },
      downstream: { status: 'not shown', error: 66, na: ['over'], note: 'At Final inspection, the agent at Turning and milling, against 68% without it, 8.4% of its variation, within chance (46 of 200 shuffles as high), the second half from the first; elsewhere nothing.' },
      'progress-outputs': none('No products recorded.'),
      'progress-telemetry': none('Parts are reported by agents, not tools.'),
      deviations: { status: 'partial', note: 'At half-way, a summed overrun followed by the steps still to come running over 34% of the time, a single step’s 27% (18% overrun): about twice the base.' },
      floors: {
        status: 'not shown', over: 0.02, na: ['error'], note: 'On performance with its risk, admitted agents, against the excluded’s 0.17, but on 9 agents (5 of 50 placebos as large, resampling agents −0.02 to +0.18); against forecasts that know the agent, 0.09 against 0.17 (14 of 50); on exposure, counted from the export only, no gain.',
      },
      contracts: {
        status: 'tested', note: 'Calibrated, a little cautious (0.15 over at r = 0.8); from the eligible agents’ records alone, no better.',
      },
      extension: none('No findings recorded.'),
      'job-whole': { status: 'partial', note: 'After the same agent’s step, 0.72 times as long, faster for 80% of agents; within like projects 0.80, faster for 67%; on 5 and 6 agents.' },
      allocation: { status: 'not shown', note: 'The top pick did 43 of 167 jobs scored, within like cases 0.99 times the others, 21 of 50 placebos as quick.' },
      thinning: { status: 'partial', error: 61, over: 0.34, note: 'From 10 past projects, forecasting 138 against the reference class forecast’s 61 (58%, 0.38 over); from all, 33%; from 30, 40% against 56%; with 90% of records dropped, the whole project 46%, the reference class forecast none.' },
      'context-spread': {
        status: 'not shown', na: ['error', 'over'], note: 'The agent’s spread does not persist (+0.19 between halves, on 10 agents); too few tools.',
      },
      'context-apart': { status: 'partial', na: ['error', 'over'], note: 'Within the week and like cases, against the model’s forecast, agents differ at Quality control (4.1% of the variation, 2 of 200 shuffles as high), on 4 agents, too few to test persistence; the other jobs too few. Agents and tools go together.' },
      'along-paths': none('Each project’s route is a chain and its steps rarely overlap, so the path and the sum agree.'),
      'sum-percentiles': { status: 'tested', over: 0.23, na: ['error'], note: 'Accumulated; the steps’ r = 0.8 values summed 1.10 times larger (0.18 over).' },
      correlated: { status: 'tested', error: 35, over: 0.20, note: 'A fitted correlation (0.21); without it, the steps independent, 34% (0.23 over).' },
      interaction: { status: 'partial', na: ['error', 'over'], note: 'Projects with more distinct steps run over more (rank correlation 0.38).' },
      'next-node': { status: 'not shown', note: 'No skill (−0.06), half the projects with a matching past.' },
      selfselect: none('Projects are assigned.'),
      selection: { status: 'tested', error: 34, over: 0.21, note: 'With the descriptors, on the 125 projects both forecast; the reference class forecast 41%, 0.31 over.' },
      'metric-kind': none('Both metrics are amounts.'),
      'cold-start': none('No plan recorded.'),
      merge: none('Each project’s route is a chain, so no paths meet.'),
    },
    appendix: (
      <>
        <h2>Appendix A: The master process</h2>
        <Figure caption="The master process: each step in its job's lane, the products passed between steps named on the arcs; solid arcs within a job, dashed between jobs, recorded in colour, reasoned in grey.">
          <img src={processImage} alt="The machine shop's master process" style={{ width: '100%', height: 'auto' }} />
        </Figure>
      </>
    ),
    metric: 'Hours worked',
    scoring: (
      <p>
        The 155 projects that lie whole within the export are those scored, each forecast from every other
        project&rsquo;s records (leave-one-out), three months being too short for blocks in time; they were also
        forecast by month from earlier projects only. The reference class forecast matches on the same descriptors as
        the model.
      </p>
    ),
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, forecast from all agents&rsquo; records in the first half of the dates, is
          calibrated, a little cautious, against what its holder did, Quality control&rsquo;s cautious (0.12) and Round
          grinding&rsquo;s optimistic (0.27).
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The process baseline is wide but calibrated. The quantity of Ordered parts carries the gain, scaling the
          steps whose time grows with the batch: Turning and milling 36%
          against the plain median&rsquo;s 55%, Round grinding 44% against 70%, Lapping 47% against 58%; Flat
          grinding, Laser marking and the checks gain little or nothing. The Part&rsquo;s type adds nothing to the
          whole project once quantity is known. The reference class forecast on the same descriptors runs over too
          often. Forecast by month from earlier projects only, the model holds (36%, 0.20)
          and the reference class forecast does worse (55%, 0.24). A project&rsquo;s steps tend to run long together:
          accumulated with the fitted correlation, the whole project is forecast no closer than as independent, but
          calibrated.
        </p>
        <p>
          Scored at the step each applies to, once the step is ready, the contexts mostly make the forecast worse,
          splitting the records too finely: Turning and milling 36% with none, 41% to 52% with each; Round grinding
          44%, 52% to 63%. The shift at the Machining check gains in the first half of the orders (no placebo as
          good) but is level in the second, and the agent at Flat grinding and the weekday at Packing
          add two points; the machine and the load help at
          none, and machines 4 and 5 take alike within like orders. On the whole project too, beside the descriptors,
          none moves it more than two points, as agents specialise and who did the work says much of the Part and
          quantity the descriptors already carry. An agent&rsquo;s own records help only at Machining
          check and Laser marking, for some agents.
        </p>
        <p>
          Within one week and like cases, where who takes an order comes nearer chance, and against the
          model&rsquo;s forecast, agents differ at Quality control, but too few to test whether their order holds
          across the halves of the dates; the other jobs have too few steps in such cells. Counted from the
          export&rsquo;s first day, over three months, workers get quicker at Final inspection with their own
          records there, but too few workers to rely on; the other steps have too few.
        </p>
        <p>
          A criterion on an agent&rsquo;s <em>r</em> = 0.8 value admits agents who overrun the model&rsquo;s
          forecast less, but on few agents: placebos admitting as many at random sometimes do as well, and
          resampling agents the gap reaches below zero. Against forecasts that know the agent the gap narrows. A
          criterion on the typical value gives a smaller gap (0.06 against 0.15). With exposure counted only from the export&rsquo;s first day, a criterion of five records
          at the job makes the contracts no better (37% against 38%). A rare Part type is forecast from the steps fitted on all
          types from its first projects, until its own records catch up.
        </p>
      </>
      ),
      Control: (
        <p>
          During progress, the hours still to come after one to six steps are forecast at 34% to 41%, against 56%
          to 96% for the whole project given the hours spent, calibrated, and closer in 71 projects against 5 after
          six. The projects take 31 distinct processes, so which
          steps remain says much of what is left: against those steps forecast whole, from the past projects that
          ran them, the model is level after one step (closer in 64 against 61) and leads from the second (73
          against 50, p 0.05). Pooling each step across every route, rather than the same route
          only, keeps the forecast calibrated (0.15 to 0.22 over, against 0.18 to 0.31) and forecasts 18 projects
          the same route cannot. With half a project done, a summed overrun, and less so a single step&rsquo;s, is
          followed by the steps still to come running over their own forecast more often: a modest warning. The project&rsquo;s record so far, over, under or on its forecasts, helps a
          little as a context for the steps still to do: after one step 34% against 37%, closer in 79 projects
          against 51 (p 0.02), where its placebo gains nothing. Where a
          project&rsquo;s Finishing grows after its job has begun, the contract offered when the job began runs over
          far too often, and the contract re-issued from the grown selection is near calibrated. Who did the
          earlier work tells nothing beyond chance at Final inspection.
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
        name, and the activities grouped by kind into 10 operations: turning and milling (with its setups, rework and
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
    limits: ['L1'],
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
          The source records no specification, so one was taken as what a work order specifies: the Ordered parts, with their quantity,
          necessitating Final inspection and Packing; the Part, its type a categorical descriptor (13 types); the
          Part&rsquo;s features, each necessitating the steps that make it, the Machined form (Turning and milling and
          Machining check), Laser marking, Flat-ground faces, Hardening, Lapped faces and Round-ground diameters; and a
          Revision, necessitating Fixes and changes. The source records the operations, not the features, so each
          project&rsquo;s selection was read back from the steps it reached (S1): 31 distinct selections in all.
        </p>
      ),
      choices: (
        <>
          <p>
            In the master, the Quality control job holds the Machining check and Final inspection steps (the same agent in 95% of projects with both),
            Finishing holds Laser marking, Flat grinding and Lapping, and each other step is its own job. Setup and
            production were kept in one step, setup being a fixed part of its hours and production growing with the
            quantity.
          </p>
          <p>
            The reasoned arcs follow how the work depends and the order the records mostly take, as Appendix A
            shows. The hours are worked hours, a median 0.12 of a project&rsquo;s span, so
            they are summed as effort, and the forecast does not rest on the arcs: each dropped alone, half of them
            dropped, or each job&rsquo;s steps chained at random, the whole project is forecast at 34%.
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
