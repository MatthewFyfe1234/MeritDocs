import { Cite } from '@/components/paper';

export function Discussion() {
  return (
    <>
      <h2>Discussion and limitations</h2>
      <h3>Implications</h3>
      <p>
        <strong>Comparability across agent types</strong> follows from breaking roles down into defined steps. Each
        step is recorded alike whoever executes it, so a person and an artificial agent can be compared at the same
        step, the records showing which serves better. An artificial system can equally be used as a tool, its
        effect on performance measured like that of any other innovation. The same breakdown gives work its structure and a common frame for
        reporting, each record attributed to whoever produced it.
      </p>
      <p>
        <strong>Reduced overhead</strong> across estimating and project management. Conventionally an estimator
        reads the specification and prices the work from it, and a planner turns it into a schedule. Here both the
        forecast and the plan are derived directly from the need (the specification), the forecast learned through
        the trace. Other parts of the management role are distributed across the model, as work is offered as
        contracts to eligible agents and progress read against the forecasts as each step completes.
      </p>
      <p className="paper-todo">
        <strong>Recursive self-improvement</strong> becomes governable within a system weighed on several metrics,
        driven by the resolved priorities of the human parties to it.<span className="paper-todo"> SNN is safe by construction: it is a
        white box, forecasting rather than acting, its forecasts checked against the records as they arrive, and
        innovation is rewarded only as it serves explicit priorities set by those parties; and where artificial agents propose changes to it, each is adopted only on its record, a
        statistical counterpart to guaranteed safe AI&rsquo;s proofs against a formal model <Cite id="dalrymple2024" />.</span>
      </p>
      <p>
        <strong>The breadth of application</strong> extends as far as parties share enough metrics and descriptors to be compared. Firms
        working by different processes, as in timber frame and steel, can be compared on time, cost or carbon for
        needs described alike, such as a house&rsquo;s floor area, and where they also share steps, at each step.
        Where processes are proprietary, as in much of manufacturing, a process space may stay within a firm, while
        its metrics and descriptors can still be shared.
      </p>
      <h3>Implementation</h3>
      <p>
        <strong>Resolving several parties&rsquo; priorities</strong> can be done in a number of ways beside weighting
        each party&rsquo;s say or narrowing to a frontier (Section 3.5). They may be set in layers, a regulator setting a baseline, an organisation its own
        above it, and the client&rsquo;s priorities applying within the range that remains, the limits at each layer
        visible to the client or not. They may be set in strict order, a lower priority only breaking ties in a
        higher. Which serves best is left to implementation.
      </p>
      <p>
        <strong>Forecasts as targets</strong> come under the pressures any measure does once decisions rest on
        it <Cite id="campbell1979" />. Once a forecast is a term of a binding contract, work may expand to meet it
        where agents are paid for their time, the Parkinson effect <Cite id="gutierrez1991" />, and the trace
        absorb the longer durations, so that later forecasts drift. Paid for what they deliver, agents gain instead
        by finishing early, though effort may then shift away from what goes unrecorded.
      </p>
      <p>
        <strong>Integrity of records</strong> should rest on sources independent of the agent&rsquo;s own account, such
        as telemetry, metered materials or the handoff of a product. Records wrong but consistent within a project can be checked across projects, against an
        agent&rsquo;s working hours or pay.
      </p>
      <p>
        <strong>Artificial immunity</strong> follows from pruning only selectively, as the immune system keeps memory
        cells for what it has met. As conditions and contexts change, earlier knowledge fades, and is rebuilt at cost when
        they return, as with clients&rsquo; priorities swinging back, a supply that resumes, a season, a tool brought
        back, a material revived or a regulation reversed. In the network, whatever returns is forecast from what was
        learned before, so adapting to the present does not erase the past.
      </p>
      <p>
        <strong>Storage and search</strong> grow with the network, since keeping every unit costs storage and
        enlarges the space of options to be searched at each query. A fit can be
        updated from summaries of past records, such as their sufficient statistics, older records summarised
        with age<span className="paper-todo">, and the trace split into more than one record type for ease of
        retrieval, deliveries kept apart from metric values</span>, which the model leaves to implementation.
      </p>
      <h3>Limitations</h3>
      <p>
        <strong>Identifying the effects of contexts</strong> rests on their records being sufficiently mixed, each
        context sharing executions with the others. It also rests on the process and descriptors capturing what makes
        work easier or harder, since an agent who takes work easier than its descriptors say appears better than it
        is.
      </p>
      <p>
        <strong>A job is contracted whole</strong>, to one agent or team, so its steps cannot be split between
        contracts. Choosing a team&rsquo;s size, from the forecasts the model gives at each size, how a team divides
        its work, and handing a job on partway fall to an implementation.
      </p>
    </>
  );
}
