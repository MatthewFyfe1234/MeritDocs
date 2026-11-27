import { Rev } from '@/components/paper';

export function Conclusion() {
  return (
    <>
      <h2>Conclusion and future work</h2>
      <Rev block>
        <p>
          <strong>Contribution.</strong>{' '}
          <span className="paper-todo">
            The principal contribution restated; the conceptual position; the six technical contributions named in a
            line.
          </span>
        </p>
        <p>
          <strong>What the evaluation shows.</strong>{' '}
          <span className="paper-todo">
            Mechanisms verified, formalism built over real domains, forecasts calibrated, context in the trace as a
            capability, criteria on performance improving allocation, progress read from a tool&rsquo;s telemetry in one
            source, criteria on experience as the model counts it admitting steadier agents rather than marking learning.
            Untested: accuracy beyond that, self-selection on real data, clinical validity. The ideal dataset (effort by step and named executor, real dates, many project types)
            was not found: evidence on finer forecasts is partial but consistent, an improvement where executors or
            context drive performance (Moodle&rsquo;s integrators, the weekday, sparse case types) and none where
            durations are set otherwise (judges, deadlines). After the Section 5 rewrite.
          </span>
        </p>
        <p>
          <strong>Future work.</strong>{' '}
          <span className="paper-todo">
            A focused study generating the dedicated data in a real-world domain with frequent projects: effort by
            step and named executor, real dates, self-selected jobs. It would test finer forecasts, exposure
            predicting performance, eligibility criteria improving allocation, and self-selection and contracts against real
            behaviour. Domain unnamed. Model extensions are left to Section 6.
          </span>
        </p>
      </Rev>
    </>
  );
}
