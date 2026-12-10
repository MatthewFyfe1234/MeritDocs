import { Cite, Rev } from '@/components/paper';

export function Discussion() {
  return (
    <>
      <h2>Discussion and limitations</h2>
      <Rev block>
        <h3>Implications</h3>
      </Rev>
      <Rev block>
        <p>
          <strong>Reduced overhead</strong> across estimating and project management. Conventionally an estimator
          reads the specification and prices the work from it, and a planner turns it into a schedule. Here the
          forecast is read from the specification directly, its association with delivery learned through the trace,
          and the process follows from it by derivation. Much of the management role remains. Turning forecasts into costs and dates, with rates, availability and
          calendars, as estimating does, is a direct extension the model leaves for now. The model informs but does
          not make the decisions of baseline scheduling under finite resources, time/cost trade-offs and the corrective
          actions project control calls for. Management also sets the policy the model reads (the tolerated risk, the
          eligibility criteria and the pool of agents), handles what the model leaves out, and
          carries the wider work of leading a project, among its stakeholders and suppliers.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Modular operations</strong> give the repetition Flyvbjerg seeks in replicable modules of project
          design, because it drives learning <Cite id="flyvbjerg2021" />. SPD finds it in the operations instead,
          where it occurs far more often, down to the step, and persists across a much wider range of
          product variation. It looks to the agents and tools with demonstrated capability at those operations, so a
          product can vary and still be delivered by those shown able to deliver it. A project need not then standardise its product to gain from repetition.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Forecasting the process</strong>, beyond extending it as findings arrive, draws on the
          trace&rsquo;s record of which nodes have followed which across past projects, so the likelihood of a further selection can be
          read from it, given the current selection and its descriptors, where stochastic networks give their branches
          probabilities in advance <Cite id="pritsker1966" />. A forecast could then cover the processes a project may
          yet take rather than only the one selected so far, as when a clinician gives an 80% chance that a finding is
          benign, here tied to the steps and resources each outcome would need.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Schedule risk analysis</strong> can draw its distributions from the trace, each step&rsquo;s under
          its own descriptors and context. Monte Carlo sampling over the derived process can then draw the context
          itself, shared factors such as the weather first, as driver-based schedule risk analysis
          does <Cite id="hulett2009" />, then the agents, tools and materials each job might take, and even the
          selection&rsquo;s further extensions, preserving the correlation independence leaves out. The same
          simulation gives each step&rsquo;s sensitivity <Cite id="vanhoucke2015" />, and by extension each
          resource&rsquo;s.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Carbon accounting</strong> follows from the metrics the trace records. A project&rsquo;s carbon
          sums, over its steps, a workspace baseline on each step&rsquo;s time, a quantity per action, such as a nail
          fired, and the carbon embodied in its material. It can be forecast before work starts and read from the
          records as work proceeds, attributed to the steps, tools and materials that produced it, a slower execution
          costing carbon as well as time.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Artificial agents</strong> that perform steps are recorded like any other, so one can be
          compared with a human agent in its place against a fixed process, on the same steps, descriptors and
          metrics. Benchmarks of whole tasks <Cite id="mazeika2025" /> cannot show where in the work an agent falls
          short, while the process, with the metrics and outputs each step should give, lets activity
          logs <Cite id="chan2024" /> be read and a failure located. An AI that a person uses
          to perform a step is instead a tool, recorded against the steps it is used in. A new model version has no
          history of its own, and so starts from a given forecast, as Section 3 sets out.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Aligned objectives</strong> follow because each record is attributed to those who produced it,
          and each contract states what is expected before work begins, so compensation can be pegged more closely
          to contribution, bringing a worker&rsquo;s objectives closer to their employer&rsquo;s. Pay tied to recorded measures
          has known costs, such as effort shifting to what is recorded <Cite id="holmstrom1991" />. Attribution separates the
          effects of agent, tool and material, so the value each contributes can be identified, and so rewarded, in
          any individual context. Tying pay to forecasts sharpens the risk, taken up below, that they become
          targets. Records attributed to individuals also raise concerns of surveillance. Ownership is
          the lever here, since a record an agent holds serves as a credential rather than a means of watching them,
          though custody of the trace lies outside the model and is not explored here.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>A shared instrument</strong> for reporting across an organisation forms where the master and
          trace are open to read: for setting pay, for seeing shortages of resources and how they are
          trending, and for workers seeing where they can improve.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>An open specification</strong> follows from separating what is specified from who delivers it. A master
          held in common, against which a client states their requirements, would let the work go directly to those
          the trace shows able to do it, without a contractor between them to translate and allocate it. Its upkeep
          would be open to those who do the work.
        </p>
      </Rev>
      <Rev block>
        <h3>Implementation</h3>
        <p>
          Many implementation concerns, considered below, fall outside the management of individual projects. Beyond them, the
          model covers only the master and the trace, the minimum the method needs.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>The data it needs is largely recorded already.</strong> Apart from the trace, the model&rsquo;s
          inputs are held in systems an organisation typically keeps: agents and their qualifications in human resources
          and learning systems, their availability in workforce management, materials in inventory and supply-chain
          systems, tools in asset maintenance systems and the master specification in product configuration. The
          trace is the one input recorded for each project. In manufacturing, execution systems record much of it.
          Elsewhere it may be logged by hand, or read from the signals of software, tools and vehicles, as the wall
          frame&rsquo;s nail gun is read.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Authoring the master</strong> has a cost, but since the master represents work that already
          exists, known to those who do it, authoring it forms a shared understanding of how that work is undertaken,
          of value in itself. It could be initialised from existing logs, with clustering expected to group records into steps and
          jobs, and process discovery to order them <Cite id="vanderaalst2016" />. The specification, the checking of
          the mapping, the naming of what is found, and any steps or rare variants that leave little record would
          still fall to its authors. Where the master is wrong, those who do the work can, in principle, see it, because
          the process and products it derives will not match the work as it is done, and the error is corrected in
          one place. Whether an organisation&rsquo;s culture allows the master to be kept collaboratively, and how
          that might be fostered, is an open question.
        </p>
      </Rev>
      <p>
        <Rev minor><strong>Changes during execution</strong></Rev><Rev>, including selection, deselection or
        descriptor modification once work is in motion, come with no safeguards in the model. A late change can force rework, and a deselection can leave completed work with no place in the process,
        though its records, and so what it cost, still stand. Which descriptors lock once the steps they scale have
        run, and which changes are reworked instead, is left to an implementation, though it may later be brought
        into the model.</Rev>
      </p>
      <Rev block>
        <p>
          <strong>Correlated deviations</strong>, where a project departs far or one way from its forecast, point to
          a source its steps share that the specification or trace does not record. Until it is found, forecasts
          made before those steps run understate the risk <Cite id="vandorp1999" />, most in a contract, whose steps
          share their agent, though where paths converge the maximum is instead
          conservative <Cite id="kleindorfer1971" />. Investigating the cause after the fact, and recording it as a
          descriptor or context, lets later forecasts carry it, and the simulation set out among the implications
          preserves the correlation meanwhile.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Market dynamics</strong> follow from agents claiming contracts, a market for steps in which
          incentives decide how agents come to be eligible for demanding work, and whether they take it up. By default a contract goes to whichever eligible
          agent claims it first, and nothing rewards taking a hard job over an easier one, so hard jobs may go
          unclaimed. Floors also exclude newcomers, who cannot gain the exposure a step requires except by exposure
          credited from outside the trace. A contract could carry a range of its forecast, rather than the
          baseline alone, with reward rising toward its better end. How contracts might reward taking up hard jobs, and gaining
          eligibility for them, is a matter for the organisations or markets that offer contracts, and unexplored
          here.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Forecasts as targets</strong> come under the pressures any measure does once decisions rest on
          it <Cite id="campbell1979" />. Once a forecast is a term of a binding contract, work may expand to meet it
          where agents are paid for their time, the Parkinson effect <Cite id="gutierrez1991" />, and the trace
          absorb the longer durations, so that later forecasts drift. Paid for what they deliver, agents gain instead
          by finishing early, though effort may then shift away from what goes unrecorded, as noted above.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Integrity of records</strong> rests on sources independent of the agent&rsquo;s own account, such
          as telemetry or metered materials, against which progress can be read from what a step should receive and
          produce. Records wrong but consistent within a project can be checked across projects, against an
          agent&rsquo;s working hours or pay.
        </p>
      </Rev>
      <Rev block>
        <h3>Limitations</h3>
      </Rev>
      <Rev block>
        <p>
          <strong>The project unit</strong> bounds both worked examples, production in the timber-frame panel
          and maintenance in the care of a patient&rsquo;s health, each with a specification of its own. Production taken a batch or unit at a time fits it, as in the data reports&rsquo; tablets and
          machine shop, but continuous production, with no unit to bound a project, has not been generalised to or
          tested.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>The project&rsquo;s boundary</strong> is fixed by the master, whose terminal stands for outside the
          process at either end. A project that delivers an intermediate product, as a factory making only panels,
          or receives one made elsewhere, as a site receiving them, needs a master of its own. A master could
          instead set the furthest product delivered and the rawest input received, each project choosing its
          boundary within them.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Choosing between processes</strong> for the same product, as offsite construction against
          traditional, lies above any one project. The model accumulates forecasts within a project&rsquo;s process,
          and comparing alternative selections by them is not yet modelled. It is one reason the operators of
          accumulation are left open, since a choice across alternatives takes a minimum where converging paths
          within a process take a maximum.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Specifications as subjects of many processes</strong> are not yet modelled. Each master specification is
          currently served by one master process. One intended extension is a master specification shared by every process
          its instances are subject to, so that a building&rsquo;s selection carries from its construction into every
          maintenance project after it, a person&rsquo;s into a hospital stay, a course of physiotherapy or a
          driving course, or a forest&rsquo;s poor maintenance bears on a later wildfire, the effect of one project
          informing another.
        </p>
      </Rev>
      <Rev block>
        <p>
          <strong>Product definition</strong> lies outside the master, which names its products without
          specifying them, so what form a
          cutting list should take rests on the tacit understanding of those doing the work, and an
          agent without that understanding, an AI in particular, may need it stated. Product templating, with a
          check of conformance, would extend the model to do so without changing its structure.
        </p>
      </Rev>
      <p>
        <Rev minor><strong>The granularity of the contract</strong> is the whole job, offered to and taken by an
        agent</Rev>
        <Rev>
          {' '}or team. Choosing a team&rsquo;s size, from the forecasts the model gives at each size (the modes of
          multi-mode scheduling), how a team divides its work, and handing a job on partway fall to an
          implementation.
        </Rev>
      </p>
      <Rev block>
        <p>
          <strong>Self-selection</strong> biases the trace. Agents choose their jobs, for pay, ease or any other
          reason, so forecasts conditioned on an agent, and the premise that exposure predicts performance, are
          confounded much as dosing is in Section 4. Random assignment, as of judges to cases, removes the
          confounding, and allocating a share of work, as a check on choice, would reveal the bias in use. The
          contract&rsquo;s forecast pools over agents, so those faster than the pool gain by claiming and slower
          ones overrun, and claims sort agents in ways the forecast does not reflect.
        </p>
      </Rev>
    </>
  );
}
