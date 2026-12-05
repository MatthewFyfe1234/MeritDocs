import { Rev } from '@/components/paper';

export function Conclusion() {
  return (
    <>
      <h2>Conclusion and future work</h2>
      <Rev block>
        <p>
          SPD starts from the position that the operations a project needs belong to a domain that exists before and
          beyond it. From there it derives each project&rsquo;s process from a selection within a master
          specification, forecasts each step at a tolerated risk from a trace attributed to the resources involved,
          sets eligibility from the same trace, and reads progress against each job&rsquo;s contract by the mechanism
          that forecasts it. The plan, its forecasts and the record of the work refer to the same steps by
          construction.
        </p>
        <p>
          Built over fourteen sources, the model held each source&rsquo;s data without change to its structure. Its
          forecasts are calibrated within chance where tested leave-one-out, and pull ahead of the reference class
          forecast as work proceeds, completed steps replacing their forecasts. Descriptors and context help where
          they bear on the work and add little where they do not, and criteria on performance admit agents who
          overrun less. Self-selection against a contract&rsquo;s forecasts, and the use of forecasts at the point
          of care, remain untested on real data.
        </p>
        <p>
          No source records all the model would use: effort by step and named agent, real dates and work taken up
          by choice. A study gathering such data in a domain with frequent projects would test finer forecasts,
          exposure as a predictor of performance, and self-selection against contracts. Extensions to the model, from
          a specification that persists across a lifecycle to forecasting the process itself, are set out in
          Section 6.
        </p>
      </Rev>
    </>
  );
}
