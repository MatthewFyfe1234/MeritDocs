import { Cite, Rev } from '@/components/paper';

export function Introduction() {
  return (
    <>
      <h2>Introduction</h2>
      <p>
        Project planning methods typically separate three functions that ought to inform one another. They
        derive process structure by hand rather than from a specification of the product; they forecast performance
        from assumed or generic distributions, or from <Rev minor>history rarely attributed to both the step and the resource
        that performed it</Rev>, rather than from a recorded history of the <Rev minor>resources</Rev> involved<Rev minor> at
        each step of the process</Rev>; and they coordinate who does the work
        through central assignment, <Rev>by judgment</Rev>, rather than letting it fall out of <Rev minor>a trace left by work already done</Rev><Rev>, from sources such as manual records, telemetry and filed documents. Control
        measures progress against a baseline kept apart from the work, rather than being informed by that same trace. Plan, forecast and record then
        have to be reconciled by hand.</Rev>
      </p>
      <p>
        This paper takes the position that projects are drawn from an operational domain that exists before
        and beyond any of them. <em>Products</em> are delivered by operations afforded by the <em>materials</em> worked
        and bounded by the capabilities of the <em>tools</em> and <em>agents</em> that work them. <Rev minor>The range of variation in a product and the operations that deliver it belong</Rev> to <Rev minor>that</Rev> domain, not to any one <em>project</em>.
      </p>
      <p>
        This position is what lets the three functions inform one another. Process can be derived rather than designed, because
        the operations a product needs already exist and only have to be selected. <Rev>Their order can be inherited rather than planned, because what one
        operation passes to another determines which comes first.</Rev> History can accumulate <Rev minor>at the operation and inform forecasting</Rev>, because
        the same operations recur across projects even when the projects themselves are unique. <Rev minor>Resource choices can
        be informed by the same history, because experience is recorded against operations</Rev> that
        outlast any one project. <Rev>Progress can be read from the work itself, because what each operation
        receives and produces is known before it begins.</Rev>
      </p>
      <p>
        <Rev minor>
          Stigmergic Project Delivery (SPD) represents the space of variation in a product as its <em>master
          specification</em>, and the operations available to deliver it as its <em>master process</em>, a{' '}
          <em>mapping</em> between them yielding the process for any <em>selection</em>. Each project begins by
          selecting the nodes its product requires and setting the values of their <em>descriptors</em>. Its process is <em>derived</em> from that selection, and <em>extended</em> if
          the selection grows during execution. The <em>trace</em> of earlier projects, held on the master process,
          informs the <em>forecast</em> of each step&rsquo;s metrics, such as time or material usage, and which agents
          are <em>eligible</em> for each <em>job</em>. Eligible agents self-select to take up a job&rsquo;s{' '}
          <em>contract</em>, whose execution adds to the trace, showing progress against its forecasts.
        </Rev>
      </p>
      <Rev block>
        <p>
          We extend stigmergic coordination to the interdependent jobs of whole projects, through
          one conceptual and six technical contributions. The conceptual contribution is the
          position above. Operations are the modular unit of delivery, and they belong to a domain that precedes and
          outlasts any one project, so a project&rsquo;s process can be derived, and its forecasting, coordination and control can draw on a cumulative trace of many projects. A project can then gain from repetition without standardising its product, where modular project design seeks it in replicable modules of the product <Cite id="flyvbjerg2021" />. The technical contributions build on this position.
        </p>
        <ol>
          <li>
            <strong>Easing data scarcity through what work already records.</strong> Projects rarely repeat, but their
            steps, and the resources they draw on, recur, so what the work already records can
            be attributed to them in a trace.
          </li>
          <li>
            <strong>Forecasts as an output of the model.</strong> Methods from activity-on-node planning to schedule
            risk analysis take each activity&rsquo;s forecast as an input. Where operations repeat within a domain
            against a described specification, each step&rsquo;s forecast and its risk are produced from the trace
            instead, once it holds enough records, for any metric the trace records, not only time.
          </li>
          <li>
            <strong>Exposure and eligibility.</strong> Exposure is attributed to each resource, such as an agent, a tool
            or a material, so forecasts and eligibility can rest on its own record rather than a pooled one.
          </li>
          <li>
            <strong>Derived contracts.</strong> Each job&rsquo;s contract states the products it receives and produces,
            and its forecasts. Everything the model produces refers to the
            same steps and products by construction.
          </li>
          <li>
            <strong>Forecasting, risk and control by one mechanism.</strong> Progress is read live from the trace, against what each contract
            anticipates, rather than from a judged percentage complete, and the project&rsquo;s forecast and its risk
            update as recorded values replace forecasts.
          </li>
          <li>
            <strong>Extension during execution.</strong> The selection and its process can grow during execution.
          </li>
        </ol>
      </Rev>
      <p>
        Section 2 positions SPD against prior work. Section 3 gives the model<Rev minor>, and</Rev> Section 4
        works two examples. <Rev>Section 5 evaluates the model, Section 6 discusses its implications and
        limitations,</Rev> and Section 7 concludes.
      </p>
    </>
  );
}
