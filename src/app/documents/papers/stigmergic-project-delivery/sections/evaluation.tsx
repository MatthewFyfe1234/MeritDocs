import { Cite, M, Rev } from '@/components/paper';

export function Evaluation() {
  return (
    <>
      <h2>Evaluation</h2>
      <Rev block>
        <p>
          The model was tested on real records, as set out in the supplementary data reports, one per source and a
          central report combining them. The results are preliminary and not yet fully checked. Critically, no source
          was found with descriptors extensive enough for good forecasts to be expected, so the results show several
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
            at <M>{"r"}</M> = 0.8 less than those excluded, in 23% of cases against 42% in
            Moodle <Cite id="tawosi2022" />, and 15% against 25% in the machine shop.
          </li>
          <li>
            <strong>Control.</strong> Once a step is done, forecasting the steps that remain is closer than forecasting
            the whole project given the time spent, with a typical error of 32% against 53% in the machine shop and 53%
            against 64% in Moodle. Most of the gain is in knowing which steps remain.
          </li>
          <li>
            <strong>Forecasting.</strong> From ten past projects, the model forecasts about twice as many projects as a
            reference class can in the machine shop and DSLIB&rsquo;s construction projects.
            Where both can forecast, its accuracy at the start is mostly similar or modestly better. In construction, the
            contractor&rsquo;s own plan, scaled by past overruns, was closer.
          </li>
          <li>
            <strong>Context.</strong> The weekday took the typical error on Moodle&rsquo;s testing from 80% to 55%. Most
            other contexts, including the agent, added little.
          </li>
          <li>
            <strong>Untested.</strong> No source records agents choosing work against a contract&rsquo;s forecasts.
          </li>
        </ul>
      </Rev>
    </>
  );
}
