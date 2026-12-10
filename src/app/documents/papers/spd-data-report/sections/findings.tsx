import { Figure } from '@/components/paper';
import { Legend, Summary } from '../checklist';
import { sources } from '../sources/all';

export function Findings() {
  return (
    <>
      <h2>Findings</h2>
      <p>
        Each claim is marked by the most any validated source shows, with the sources that show it in full or in part.
        Each source&rsquo;s report carries the same table, marked for that source, with its figures.
      </p>
      <Legend preliminary />
      <h3>Plan</h3>
      <Figure table breakable caption="The claims at Plan.">
        <Summary datasets={sources} stage="Plan" />
      </Figure>
      <p>
        Every source was translated into the model&rsquo;s objects. Since the specifications were
        reconstructed from historical records, this shows that the model can represent the data. Whether a
        specification written before the work selects the right process would need to be tested in a live deployment.
        Contracts followed from the authored masters.
      </p>
      <p>
        In the rare cases where the top-ranked eligible agent actually did the job, the work went faster than for other eligible agents on similar cases in Moodle, whereas a random pick showed no advantage. But that rests on only 25 jobs, and the
        trace did not choose who took the work, so it is an association. Agents who contend for the same work
        are slower, but on harder cases, so contention is not shown to slow the work.
      </p>
      <p>
        Where agents choose their work, they choose by what the work is and return to the kinds they have done. Work
        taken up by choice runs over its forecast less often than work assigned, and its records forecast assigned
        work a little short, the bias the paper anticipates. No source offers work against a contract&rsquo;s
        forecasts, so choice against them is untested. A source recording work offered with its expected time or
        cost, who took it up, and a share of the work assigned instead, would test both the choice and the bias.
      </p>
      <h3>Forecasting &amp; risk</h3>
      <Figure table breakable caption="The claims at Forecasting & risk.">
        <Summary datasets={sources} stage="Forecasting & risk" />
      </Figure>
      <p>
        Forecasts accumulated from the steps are calibrated leave-one-out. Forward in time they run over more often
        than they allow in most sources, a little in some and badly in a few, as the reference class forecast does.
        Against it, the steps forecast as closely or more closely in all but one source, where it reads the
        descriptors on the whole project and the steps cannot. Where there are few past projects, the steps forecast
        far more projects than a reference class can, which catches up as the history grows.
      </p>
      <p>
        Where the selection is read back from the steps a project ran, these forecasts know it as it ended. Read as
        it stood when the project was filed, the steps forecast only the work then selected, and fall far short
        where the selection grows during the work, as in the loans, the mines and the courts. The reference class
        forecast, matching on the same selection, carries that growth in its past totals. Re-forecast as each part
        is added, as extension does, the steps pull ahead once the work shows its process: from the first step in
        the permits, the mines and the courts, and from the third in the loans. Where the selection does not grow,
        as in Moodle and the outbreaks, the result holds from the start. A source recording the selection as specified at the
        start, and each node added after, would test the forecast at the start as the model intends.
      </p>
      <p>
        Descriptors sharpen the forecast where they drive the work and blunt it where they do not. Most describe the whole project, so what is tested is one set of
        values scaling every step (G1). A source recording comprehensive descriptors, on the nodes whose steps they
        bear on, would test them as the model intends.
      </p>
      <p>
        Accumulation matters only where steps overlap or converge, there beating the steps&rsquo; sum and the
        critical path of medians. A job&rsquo;s steps can run long together, which a factor shared across them
        calibrates. A source recording when overlapping work started, and the waits for shared agents, would test
        it where it is hardest.
      </p>
      <p>
        Context sharpens the forecast wherever it bears on the work, as the weekday, the hour and the working
        calendar do at several steps, the effect holding within each agent&rsquo;s own records. Agents
        differ stably, but follow the case, so knowing the agent adds little beyond the descriptors. A source
        recording the time spent on each step, by hand or by telemetry, with the tools and materials it used, would
        test context as the model intends.
      </p>
      <p>
        A criterion on an agent&rsquo;s performance admits agents who overrun less in 4 of the 10 sources that test
        it, but mostly against a forecast pooled over everyone. Against one that knows the agent, the gain goes in all
        but one. A source
        with time-ordered, attributed records and comprehensive descriptors would let criteria be inferred from
        forecasts conditioned on experience.
      </p>
      <h3>Control</h3>
      <Figure table breakable caption="The claims at Control.">
        <Summary datasets={sources} stage="Control" />
      </Figure>
      <p>
        Forecasts updated as steps complete beat one for the whole project given the time or cost so far in most
        sources, the gain lying mostly in knowing which steps remain. Telemetry sharpens them further where it counts
        toward a known end, as a press&rsquo;s output against its batch. Against earned value on DSLIB the model holds level or better mid-way, though it reads the
        results of overlapping projects not known at the time. Deviations at half-way foreshadow an overrun of the
        steps still to come modestly at best. A source recording a plan and each step&rsquo;s progress against it,
        its projects run in sequence, would set the model against earned value fairly.
      </p>
      <p>
        Who did an earlier job bears on a later one where the later job checks the earlier output, as a review of
        code or the validation of a map, and little elsewhere. Which inputs a step fed by several paths
        still waits on adds nothing beyond the time elapsed, but no source records the products passed between
        steps, so what a delivered output tells is untested.
      </p>
      <p>
        Selections deepen during execution wherever the records show findings arriving, and the trace gives the
        likelihood of a further node from the selection so far, sharpened by its descriptors in some sources. Who
        made an earlier decision bears on the work it adds, as the courts&rsquo; randomly assigned judges show.
        Re-issue could not be tested as the model intends: where a plan fixes the steps none is added, and elsewhere
        the selection known when a job began is read from the work begun. A source recording when each node was
        selected, apart from when its work began, would test it.
      </p>
    </>
  );
}
