import { Cite } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';

export const machineShop: Source = {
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
      correlated: { status: 'tested', note: 'Fitted correlation 0.53; as running together 32% and 0.18 over, against 35% and 0.23.' },
      interaction: { status: 'partial', note: 'Orders with more distinct steps run over more.' },
      'next-node': { status: 'partial', note: 'No skill (−0.06), a third of orders with a matching past.' },
    },
    scoring: (
      <p>
        The 155 orders that lie whole within the export are those scored, each forecast from every other
        order&rsquo;s records, leave-one-out, three months being too short for blocks in time. Forecast instead by
        month from earlier orders only, the model&rsquo;s typical error is 36% against 33% and the reference class
        forecast&rsquo;s 55% against 41%. The model is set against the step baseline, the model with neither
        descriptors nor context, each operation against the plain median of its past records, and the whole order
        against the reference class forecast on the same descriptors. The typical error and calibration are as the
        coverage report defines them (its Section 3.4).
      </p>
    ),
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
          The step baseline, each step from its past records with neither descriptors nor context, is wide but
          calibrated (52%, 0.19 over at <em>r</em> = 0.8, on the 155 orders scored). The order&rsquo;s
          quantity carries the gain (34%, 0.14), scaling the operations whose time grows with the batch: turning and
          milling 36% against the plain median&rsquo;s 56%, round grinding 44% against 70%, lapping 48% against 59%;
          flat grinding, laser marking and the checks gain little or nothing. The part&rsquo;s type adds nothing to
          the whole order once quantity is known (35% with both). The whole-order forecast on the same descriptors runs over too often (41%, 0.31).
          Forecast by month from earlier orders only, the model holds (36%, 0.15) and the whole-order forecast does
          worse (55%, 0.45). An order&rsquo;s operations tend to run long together (a fitted correlation of 0.53):
          accumulated as running together, the whole order is forecast at 32% against 35% as independent, and
          calibrated (0.18 over at <em>r</em> = 0.8, against 0.23).
        </p>
        <p>
          Alone, against the step baseline, the worker takes the order from 52% to 50% and the machine to 51%; the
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
          of the time, a single operation&rsquo;s 45%. The order&rsquo;s record so far, over, under or on its
          forecasts, adds nothing as a context for the operations still to do (33% against 33%, its placebo 35%). Where an order&rsquo;s finishing grows after its job has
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
        once.
      </p>
    ),
    quality: (
      <p>
        Reports carry their start and completion to the minute, and their hours do not bunch on round numbers. Of a
        worker&rsquo;s reports, 49% overlap another of their own, nearly all on another order, as where a machine
        holds two orders or a worker minds two machines. Reports nested or repeated on one order and activity count
        1.5% of the hours twice; merging them left the forecasts unchanged.
      </p>
    ),
    authoring: (
      <>
        <p>
          The master process was taken from the order the records take (M4, as the coverage report labels it).
          The steps were taken as
          the ten operations, worked in seven jobs, each what one worker does for an order:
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
          passing it on. The time orders spend waiting between operations was left out. The forecasts rest on one of
          these arcs, final inspection to packing: dropped, packing runs beside the inspection, and the whole order
          is forecast at 92% against 35% as built. Each of the other 25, dropped alone, moves it two points or less.
        </p>
        <p>
          In 103 of the 209 orders with two or more steps, a step began before one the process puts ahead of it (191
          of 2,317 pairs, 8%), most of them laser marking against the grinding (17 orders each against flat and round
          grinding, many the same day) and laser marking before final inspection (9 orders, against 118 in order).
        </p>
        <p>
          The specification was taken as what a work order specifies: the work order, with its quantity, necessitating final
          inspection and packing; its part, the part&rsquo;s type a categorical descriptor (13 types); the
          part&rsquo;s features, each necessitating the operations that make it, machined (turning and milling and
          its check), marked, flat ground, heat treated, lapped and round ground; and a version change, necessitating
          the fixes. The source records the operations, not the features, so each order&rsquo;s features were read
          back from the operations it reached. The data was transformed into the model&rsquo;s form: a master
          process of 10 steps in 7 jobs and 35 arcs, with hours and rejected parts as metrics; 49 workers as agents
          and 27 tools (26 machines and the oven); a selection per order, read back from the operations it reached (S2); and 9,086 records, one per report and
          metric.
        </p>
      </>
    ),
};
