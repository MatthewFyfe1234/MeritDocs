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
      </p>
      <p>
        In the rare cases where the top-ranked eligible agent actually did the job, the work went faster than for other eligible agents on similar cases (in Moodle, the courts, and loans), whereas a random pick showed no advantage. But in each a few agents carry it, the interval resampling agents reaching no difference, and the
        trace did not choose who took the work: suggestive, an association. Agents who contend for the same work
        are slower, but on harder cases, so the contest is not shown to add to it.
      </p>
      <h3>Forecasting &amp; risk</h3>
      <Figure table breakable caption="The claims at Forecasting & risk.">
        <Summary datasets={sources} stage="Forecasting & risk" />
      </Figure>
      <p>
        The forecasts are calibrated within chance leave-one-out in MIMIC-IV, DSLIB construction&rsquo;s durations, the machine shop and DSLIB
        IT, though not DSLIB construction&rsquo;s costs, whose range is too narrow (0.38 over at <em>r</em> = 0.8), and forward in time in the pickups, the tablets and the mines&rsquo; days; the mines&rsquo; hours run
        cautious. Forward in time, the past holds only the projects already ended, so the long ones are missing from
        it and the rest run over, a little in Moodle and the loans, much in the courts, the outbreaks, SF buildings
        and the mapping, the reference class forecast as far off or further; leave-one-out, each is near calibrated.
        The steps learn also from the finished steps of projects still running: learning only from finished
        projects, as the reference class forecast must, would take SF buildings from 104% to 135% and the mines from
        0.25 to 0.31 over at <em>r</em> = 0.8. Descriptors help where they drive the work (the tablets&rsquo; Production 3% against the plain median&rsquo;s 53%,
        the machine shop&rsquo;s Round grinding 44% against 70%, MIMIC-IV&rsquo;s Bedside care and samples 47% against 77%, by case type)
        and hurt where they do not, as the loans&rsquo; amount. In MIMIC-IV the nodes selected add nothing beyond
        the case type (62% each). Steps in fewer than five projects forecast
        erratically, sometimes exactly and sometimes several times off: 6 of 14 are off by more than 100%, against 1 of
        13 in five to nine; nearly all are DSLIB&rsquo;s.
      </p>
      <p>
        Context alone helps where it bears on the work or stands for it, scored at the step it applies to, once
        the step is ready: MIMIC-IV&rsquo;s hour takes the neurologist&rsquo;s Discharge or transfer to 53%,
        against 91% for its placebo, Moodle&rsquo;s
        weekday its Testing from 80% to 55% and the loans&rsquo; hour their leads to 82%, against 93% for its
        placebos. The last two hold within each agent&rsquo;s own records, so are the time&rsquo;s, not who
        works then. Elsewhere the hour and the season differ within an agent&rsquo;s records, but too little to
        sharpen the forecast. Added to the descriptors, a context mostly adds nothing, as agents follow the case;
        the mines&rsquo; offices (41% to 38% in hours) add only alongside them, and the courts&rsquo; judges,
        assigned at random, nothing. At the step, the machine shop&rsquo;s contexts mostly make the forecast worse, and the one gain, the shift
        at the Machining check, holds in only one half of the orders. A criterion on an agent&rsquo;s <em>r</em> = 0.8
        value admits agents who overrun less in all nine sources that test it, beyond each of 50 placebos admitting
        as many at random, the intervals resampling agents clear of zero; one on the typical value fails in Moodle
        and does not clear chance in MIMIC-IV. Within one week and one kind of case, where who takes the work comes
        nearer chance, agents differ stably wherever many carry the work: the mines, the SF contractors, the loans,
        the pickups, Moodle&rsquo;s testers and reviewers and the machine shop&rsquo;s machinists. The courts&rsquo;
        judges, assigned at random, differ stably too, but by little.
      </p>
      <h3>Control</h3>
      <Figure table breakable caption="The claims at Control.">
        <Summary datasets={sources} stage="Control" />
      </Figure>
      <p>
        Forecasts updated as steps complete beat the whole project&rsquo;s given the time or cost so far in eight of
        nine sources, in some only late, the machine shop most (32% against 53% after one step, closer in 82
        projects against 32). The gain is mostly in knowing which steps remain, the remaining steps forecast whole
        from past projects doing nearly as well.
        Against earned value, the model is level on DSLIB construction and holds mid-way, where the cost performance index
        carries early overruns forward; on DSLIB IT, forecast from fifteen unlike projects, it is behind at the first
        two periods (28% against 13%, then 16% against 10%) and ahead at the third (6% against 8%). Against earned schedule, given the same dated plan it extends,
        the model mostly leads on both, scaling the plan by each step&rsquo;s overrun in the other projects; without the plan, earned
        schedule leads. In both comparisons the model has hindsight: DSLIB&rsquo;s projects overlap, so it reads final
        results not known at the time, where earned value and earned schedule read only the project so far. Telemetry sharpens the forecast where it counts toward a known end, as the tablet
        press&rsquo;s output against the batch size. Deviations at half-way foreshadow an overrun of the steps
        still to come modestly at best: about twice the base rate in the machine shop, less in the courts, the SF
        buildings and the blueprint proofs, and not at all in Moodle, the mines or the tablets.
      </p>
    </>
  );
}
