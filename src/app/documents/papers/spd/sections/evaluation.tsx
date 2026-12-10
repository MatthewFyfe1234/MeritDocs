import { Cite, M, Rev } from '@/components/paper';

export function Evaluation() {
  return (
    <>
      <h2>Evaluation</h2>
      <Rev block>
        <p>
          The model was tested on real records, as set out in the supplementary data reports, one per source and a
          central report combining them. The results are preliminary and not yet fully checked. Critically, no source
          was found with descriptors extensive enough for good forecasts to be expected, nor recording the time spent
          on the work rather than only the time elapsed, so the results show several
          of the mechanisms at work more than the accuracy they could reach.
        </p>
        <ul>
          <li>
            <strong>Descriptors.</strong> Where a source records even one or two that bear on the work, they sharpen the
            forecast considerably. The quantity ordered took a machine shop&rsquo;s <Cite id="levy2014" /> typical error
            from 52% to 34%. Each step&rsquo;s planned cost took DSLIB&rsquo;s construction
            projects <Cite id="batselier2015" /> from 62% to 5%, and with its planned duration took DSLIB&rsquo;s IT
            projects from 72% to 31%. On DSLIB these carry the plan&rsquo;s own estimate, so part of the gain is the
            plan&rsquo;s.
          </li>
          <li>
            <strong>Eligibility.</strong> Agents admitted on their past performance later overran their forecasts
            at <M>{"r"}</M> = 0.8 less than those excluded, in 28% of cases against 39% in
            Moodle <Cite id="tawosi2022" />. <Rev>Against forecasts that know the agent, the gain goes, the
            agent&rsquo;s own records already carrying it.</Rev>
          </li>
          <li>
            <strong>Control.</strong> Once a step is done, forecasting the steps that remain is closer than forecasting
            the whole project given the time spent, with a typical error of 34% against 56% in the machine shop and 53%
            against 64% in Moodle. Most of the gain is in knowing which steps remain.
          </li>
          <li>
            <strong>Forecasting.</strong> From 10 other projects, the model forecasts about twice as many projects as a
            reference class can in the machine shop and DSLIB&rsquo;s construction projects.
          </li>
          <li>
            <strong>Methods compared.</strong> Forecast forward in time, the model was as close as reference class
            forecasting or closer in all sources but one, though where the selection is read back from the steps run, it
            knew the selection as it ended. Read as it stood at filing, the model falls far short where the selection
            grows during the work, growth the reference class carries in its past totals, but re-forecast as parts
            are added it pulls ahead within the first few steps. Accumulated along the process, it beat the critical path of
            medians and the sum of the steps&rsquo; percentiles where steps overlap. Updated during progress, it matched
            or bettered earned value on DSLIB, though reading other projects&rsquo; results not known at the time. The
            contractor&rsquo;s plan, scaled by the other projects&rsquo; overruns, remained closer for construction costs, and serves the
            model best as a descriptor.
          </li>
          <li>
            <strong>Calibration.</strong> A forecast at <M>{"r"}</M> = 0.8 should be exceeded in about 20% of cases.
            Each project forecast from all the others, the machine shop&rsquo;s were exceeded in 19% and DSLIB&rsquo;s
            IT projects&rsquo;, with the plan, in 13%, a little cautious, but DSLIB&rsquo;s construction costs in 38%,
            their range too narrow. Forecast forward in time, Moodle&rsquo;s were exceeded in 23%, within chance.
          </li>
          <li>
            <strong>Context.</strong> The weekday took the typical error on Moodle&rsquo;s testing from 80% to 55%. Most
            other contexts, including the agent, added little.
          </li>
          <li>
            <strong>Partial or staged adoption.</strong> No source records everything the model uses, yet each gains
            from what it holds: the steps&rsquo; records alone forecast ahead of the reference class in Moodle and the
            animal disease outbreaks <Cite id="woah-wahis" />, a descriptor alone sharpens the machine shop&rsquo;s, and knowing which steps remain sharpens
            control wherever steps are recorded.
          </li>
          <li>
            <strong>Untested.</strong> No source records agents choosing work against a contract&rsquo;s forecasts.
          </li>
        </ul>
      </Rev>
    </>
  );
}
