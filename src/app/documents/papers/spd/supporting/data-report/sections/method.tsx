import { Cite, Rev } from '@/components/paper';

export function Method() {
  return (
    <>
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
        products pass from step to step to what the project delivers, as the paper&rsquo;s authoring conventions intend;
        each derived process is then well formed.
      </p>
      <Rev block>
        <p>
          A master authored one way may be checked against another, most usefully one inferred from the source&rsquo;s
          workflow or observed order (M1, M4) against the rules the work follows (M2). The rules state what must
          happen rather than what typically does, so where the records depart from them, the departures are findings
          rather than grounds for changing the master.
        </p>
      </Rev>
      <p>
        For each source, the nodes and structure of the master specification were inferred from what each step
        implicitly works on: the parts of what is made, or what is remediated and what it needs or is found to need.
        The nodes are bound with what is known of a project before it runs as descriptors.
      </p>
      <p>
        <strong>Note:</strong> each source report includes a visualisation of the master process created, in its Appendix A, following the conventions of the paper&rsquo;s Figure 1.
      </p>
      <h3>Selections</h3>
      <p>
        A project&rsquo;s selection is inferred in one of three ways:
      </p>
      <ul>
        <li><strong>S1, read back.</strong> The selection is read from the steps that ran.</li>
        <li>
          <strong>S2, extended by findings.</strong> Steps are added as findings are made, as an inspection&rsquo;s
          citations add theirs.
        </li>
        <li>
          <strong>S3, given.</strong> The source&rsquo;s work follows one fixed route, so each project&rsquo;s
          selection is known before it runs.
        </li>
      </ul>

      <h3>Forecasting and scoring</h3>
      <p>
        The model forecasts each step from its past records, drawing on the project&rsquo;s descriptors and the
        step&rsquo;s context, and accumulates the steps along the project&rsquo;s process, as the paper defines; the
        implementation here does so by Monte Carlo sampling, 10,000 draws. Two simpler forecasts show what each
        addition to the model gives: the process baseline, the model with neither descriptors nor context, and, at
        each step, the plain median of the step&rsquo;s past records.
      </p>
      <p>
        Only what is known before a project runs is fair to forecast from at its start, as a contract&rsquo;s
        forecast is. A selection read back from the steps that ran states what the project became, so a forecast
        from it knows the project&rsquo;s course in advance, for the model and the reference class forecast alike.
      </p>
      <p>
        Each step&rsquo;s forecast is a fit over the matching records, and the paper&rsquo;s structure leaves its
        form open: the implementation here is linear on the values recorded, with no further statistical
        refinement.
      </p>
      <p>
        Forecasts are tested forward in time where the dates are real, each block of projects forecast
        from the records dated before it, and leave-one-out where they are not or the projects are too few. Forward
        in time, the projects still running at each cut are mostly the slow ones, so a step still running is counted
        as taking at least as long as it has so far, keeping them in the history, unless it has run beyond 9 in 10
        of its kind, when it is taken as left open and dropped. The reference class forecast is treated alike. The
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

      <h3>Methods tested with or against the model</h3>
      <p>
        Each method below was tested on the same projects, with or against the model, as the source reports show.
      </p>
      <ul>
        <li>
          <strong>Reference class forecasting</strong> <Cite id={['kahneman1979', 'flyvbjerg2006']} />. DSLIB
          records estimates, so there it is tested in Flyvbjerg&rsquo;s form, as the plan scaled by past overruns,
          as on DSLIB before <Cite id="batselier2016" />. In every source, the class also forecasts the
          total from past projects&rsquo; totals, matched on the same categorical values, descriptors and selected
          nodes. Since it knows the selection, the model&rsquo;s gain over it is the masters&rsquo;; at the start, and
          during progress given the amount spent so far.
        </li>
        <li>
          <strong>Earned value management</strong> <Cite id="vanhoucke2014" />. Used unchanged: the forecasts in each
          DSLIB workbook at its tracking periods, at a factor of 1, CPI, SCI(t) and 0.8 CPI + 0.2 SPI(t). The model
          starts from the same cost spent and adds each step&rsquo;s forecast, from the other projects&rsquo;
          records, for the planned cost not yet earned. The project&rsquo;s own record so far, earned value&rsquo;s
          performance factor, is also tested within the model, as a context for the steps still to do.
        </li>
        <li>
          <strong>Earned schedule</strong> <Cite id={['lipke2003', 'vanhoucke2007']} />. Used unchanged: each DSLIB
          workbook&rsquo;s EAC(t) at a factor of 1, SPI(t) and SCI(t), taken as working days. The model extends the
          same dated plan, scaling the working days left by each remaining step&rsquo;s ratio of actual to planned
          duration in the other projects.
        </li>
        <li>
          <strong>Monte Carlo schedule risk analysis</strong> <Cite id={['vanhoucke2015', 'hulett2009']} />. The
          model accumulates as schedule risk analysis does, but draws each step from its own past records, fitted on
          the descriptors and context, rather than from an assumed distribution. Drawing steps that run long
          together as dependent, which the paper does not, is an extension tested here.
        </li>
        <li>
          <strong>The critical path method</strong> <Cite id="kelley1959" />. The critical path of the
          steps&rsquo; medians, against sampling each path at a step fed by several, where paths meet; and a
          percentile of the whole taken as the sum of the steps&rsquo; percentiles, against accumulating their
          distributions.
        </li>
      </ul>

      <h3>Checks on the findings</h3>
      <p>Where a gain could come from something other than what it is credited to, one or more checks are run:</p>
      <ul>
        <li>
          <strong>Placebos.</strong> A context&rsquo;s values are shuffled across the records and the forecast rerun,
          so a gain from thinning the records is not read as the context&rsquo;s.
        </li>
        <li>
          <strong>Like cases.</strong> Each record is compared only with those of the same type and size at its step,
          so an agent who takes easier work does not pass for a better one.
        </li>
        <li>
          <strong>Outcome kept apart.</strong> A warning read part-way is scored on the steps still to come, so the
          steps that raised it are not counted in what it foretells.
        </li>
        <li>
          <strong>Chance.</strong> A floor&rsquo;s gain is set against 50 placebos admitting as many agents at
          random, with an interval resampling agents rather than records; an agent&rsquo;s persistence against the
          agents shuffled within like cases, 200 times; and one forecast against another project by project, by a
          sign test on the projects where each is the closer.
        </li>
        <li>
          <strong>Declared in advance.</strong> Where several techniques are tried, each is fixed before it runs, so
          the best of many is not reported as found.
        </li>
        <li>
          <strong>Master varied.</strong> The inferred parts of a master, its reasoned arcs and its jobs, are dropped
          or merged and the forecast rerun, so a gain is not credited to choices made in authoring.
        </li>
        <li>
          <strong>Projects left out.</strong> The source&rsquo;s projects outside the cut are mapped onto the master
          afterwards, its steps unchanged, so the cut is shown not to have been chosen to suit it.
        </li>
        <li>
          <strong>Newcomers apart.</strong> Agents known before the cut are compared on their own, so a floor on
          experience is not credited with merely excluding new agents.
        </li>
        <li>
          <strong>Within an agent&rsquo;s records.</strong> An effect that holds within each agent&rsquo;s own
          records belongs to the time or the work, not to who does it.
        </li>
        <li>
          <strong>Random assignment.</strong> Where a source assigns agents at random, as the courts assign judges,
          an agent&rsquo;s effect is read as causal rather than as an association.
        </li>
      </ul>
    </>
  );
}
