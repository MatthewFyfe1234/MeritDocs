import { Cite } from '@/components/paper';

export function Introduction() {
  return (
    <>
      <h2>Introduction</h2>
      <p>
        Running production involves estimating the work, then planning and assigning it. Improving it involves
        finding where it underperforms, experimenting and spreading what works. Sustaining it involves
        keeping those who do the work aligned in interest and understanding, and their practice open to change, as the organisation grows and ages.
        Each function is given its own people, systems and records, while drawing on similar information about how the work is
        done, how well it is done by each measure and the range across those who do it.
      </p>
      <p>
        Organisations spend heavily on each of these functions, yet the effort often falls
        short <Cite id={['flyvbjerg2006', 'castellion2013']} />. Work is run on estimates with no systematic feedback from how it was done, and to plans that are
        brittle once the work is under way. Innovation happens in isolation, as each party improves its own part against its own
        measures, based on claimed needs and perceived benefits, judged by that party alone. The cost that falls between
        the parts, in handovers, rework, waiting and added communication, is owned by no one. Within one organisation,
        scale, staff, methods and markets change together, so the effect of any one change is hard to separate. New methods are hard to prove and slow to spread. Contribution
        is settled by judgement rather than measured, so effort goes into the games between parties and alignment
        weakens.
      </p>
      <p>
        The understanding that a product is intrinsically linked to the process that delivers it is central to this paper. Plainly stated: a need breaks down into components, each necessitating an ordered part of a greater process. Through executing that process, lessons can be learned and experience gained. Though few would dispute this, it is not how organisations and industries operate. They are organised around functions and parties, each with its own records, rather than around the process the product needs.
      </p>
      <p>
        In Stigmergic Neural Networks (SNN), the running of production and its improvement both emerge from the same
        data, structured around a process network that learns from the records of the work.<span className="paper-todo"> These records are already kept, by telemetry and
        telematics, such as sensor data and vehicle tracking, in the logs of software functions used, by hand, in
        timesheets and progress reports, or as outputs are delivered, such as documents uploaded and submissions
        recorded.</span> Delivery is stigmergic, as
        work is offered to agents whose records in a shared trace meet open criteria. Similarly, the trace shows where
        the frontier challenges lie as priorities shift, so those who do the work can propose improvements, whose effect shows in the trace once
        tried, for others to adopt. Through these mechanisms the network self-organises, evolves and avoids regression.
      </p>
      <p>
        The architecture of a neural network is usually a generic shape, its units learning what they come to
        represent. Here it represents a real process, its units the steps, linked by the products passed between them.
        The input is defined within a template of what can be delivered, and activates only the steps it calls for.
        The output is the process to be executed and forecasts of its metrics, such as time, energy and materials used.        The architecture grows as the input space extends and innovations add new options, each requiring steps of its
        own.
      </p>
      <p>
        The conceptual contribution is that a domain&rsquo;s functions, running production, improving it and
        sustaining it, can be brought into one model, with its process represented as a neural network at the core.
        The technical contributions follow from this.
      </p>
      <div className="paper-todo">
        <ol>
          <li>
            <strong>The process as the architecture.</strong> The units are a real process&rsquo;s steps, the links its
            products, and the input activates only the steps it calls for.
          </li>
          <li>
            <strong>Local learning, composed by context.</strong> Each step learns from its own records as work
            proceeds, and each weight breaks down into the effects of its contexts, so the network is white box.
          </li>
          <li>
            <strong>Forecasts carried through the network.</strong> Each step&rsquo;s forecast is a distribution,
            carried forward for each metric in its own way, so the whole is forecast from its steps.
          </li>
          <li>
            <strong>Choice by priorities.</strong> Each query&rsquo;s priorities choose the process and rank the
            eligible agents by their forecasts.
          </li>
          <li>
            <strong>Improvement from a shared trace.</strong> Records pooled across parties show where optimisation is
            possible and whether an innovation holds in others&rsquo; work, and credit it to whoever introduced it.
          </li>
        </ol>
      </div>
      <p>
        Section 2 positions SNN against prior work. Section 3 gives the model, including how it learns, and Section 4
        works <span className="paper-todo">two examples</span>. Section 5 evaluates the model, Section 6 discusses its implications and limitations, and
        Section 7 concludes.
      </p>
    </>
  );
}
