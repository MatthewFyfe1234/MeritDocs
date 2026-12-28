import { Cite } from '@/components/paper';

export function BoundaryConditions() {
  return (
    <>
      <h2>Boundary conditions</h2>
      <p className="paper-todo">
        The boundary conditions fall into three groups: the model&rsquo;s limitations, its implementation, then governance and law.
      </p>

      <h3>Limitations</h3>
      <p>
        <strong>Work that does not repeat</strong> gives little basis for comparing agents, and its forecasts stay
        heuristic. This applies to the step rather than the product, since a one-off product may still be made of
        steps that repeat. It is most common in creative and exploratory work.
      </p>
      <p>
        <strong>Outcomes that arrive late</strong>, such as the durability of a building or a patient&rsquo;s
        recovery, are observed rarely for any combination of descriptor values and depend on many earlier steps, so
        separating the effects of those steps statistically takes many executions. The cause is often found more
        readily by a person, who can follow the linked records back from the outcome to the steps that preceded it.
        Their finding is a judgement, recorded and evaluated like any other (Section 4.1). Small effects spread over
        many steps remain hard to separate by either means.
      </p>
      <p>
        <strong>Hidden difficulty</strong>, seen by some agents but not explicit in the descriptors, skews who takes the
        work. Experienced agents recognise it and pass the work by, while others take it on the forecast and deliver
        worse than expected, so the cost falls on those least able to see it. The forecast learns the hidden factor
        only from those outcomes, which takes many executions.
      </p>
      <p>
        <strong>Diffusion of innovation</strong> comes with a rate limit, since an innovation&rsquo;s gain is read
        against executions without it. Innovations must be trialled apart, on executions with and
        without each, and competing innovations, which cannot be used
        together, divide the executions between them. Each combination needs enough executions to read, so the rate
        at which innovations can spread while their gains are read is bounded by how often the step is executed.
      </p>

      <h3>Implementation</h3>
      <p>
        <strong>Starting the commons</strong> depends on organising it. Several parties gain from its records
        (Section 8.2), but the gain must be seen and acted on before the value grows with participation. Those
        already serving many parties who are not connected to one another, such as an insurer&rsquo;s policyholders,
        a toolmaker&rsquo;s customers or a union&rsquo;s members, can organise it through the reach they have, and one
        that gains enough may bear the cost alone, as the resources of Wales&rsquo;s company Bomis started Nupedia,
        from which Wikipedia grew <Cite id="reagle2010" />. Those without such reach, such as workers acting alone,
        share an interest that rarely organises them by itself <Cite id="olson1965" />.
      </p>
      <p>
        <strong>Resistance from workers</strong> may slow adoption. Measurement has long served the control of
        workers (Section 3.1), so those who have been taken advantage of may read a shared record as more of the
        same, and those who doubt their own work may fear what it shows, whether or not it is weak. That a record by
        step shows strengths as well as weaknesses (Section 8.3) is learned only through participation.
      </p>
      <p>
        <strong>Compelled disclosure</strong>, where a worker who withholds their record is presumed to be hiding a
        poor one <Cite id={['grossman1981', 'milgrom1981']} />, is in tension with workers&rsquo; wish to show their
        records, to draw adopters to their innovations or show their ability to train others. Records private by
        default, as salaries are, with each worker choosing how widely to share theirs, ease the pressure.
      </p>
      <p>
        <strong>Inference beyond performance</strong> grows with the context recorded, since the richness that
        improves a forecast also reveals more of the worker: patterns of hours and absence may indicate health,
        pregnancy or union activity, data the law treats as special <Cite id="gdpr2016" />. Access to records must be
        limited to what attribution requires.
      </p>
      <p>
        <strong>Crowding out</strong> of intrinsic motivation threatens those read below the forecast even where their
        records are private, so feedback to them needs care, since a reward tied to performance then conveys that they
        do worse than is typical, the case in which the undermining is greatest. It is eased
        where performance is read by step, as most workers do better than forecast at some steps, and positive
        feedback raises intrinsic motivation <Cite id="deci1999" /> (Section 8.3).
      </p>
      <p>
        <strong>Automated evaluation</strong> is common to TBP and algorithmic management, but in TBP work is
        self-selected, the record is shared rather than made exclusive to one party and the criteria that drive reward
        are open to all. Software built over the trace could undo these differences, as platforms that own the record and hide their criteria
        do <Cite id={['kellogg2020', 'rosenblat2016']} />, though the gains each party draws from the others&rsquo;
        records favour implementations that keep them (Section 5).
      </p>

      <h3>Governance and law</h3>
      <p>
        <strong>Governing the commons</strong> is left open by the model, which sets out its levers, such as the
        criteria for eligibility, the share of work allocated and the say each party has
        where priorities compete, but not who sets them. Its claims hold where the commons meets the conditions under which shared resources are governed well
        by those who use them, among them rules its users can change, monitoring and graduated
        sanctions <Cite id="ostrom1990" />.
      </p>
      <p>
        <strong>Ecosystem capture</strong> threatens where the party that starts or hosts the commons, such as a
        toolmaker, shapes it around its own products, as a hub firm sets the rules of the ecosystem around
        it <Cite id="jacobides2018" />. A single biased definition exposes itself, as revisions to the process are
        attributed to their authors and judged by their effect on the trace (Section 4.1), but a commons shaped over
        time can tie its participants to one supplier, through the switching costs and network effects that lock users
        in <Cite id="farrell2007" />. Where the process is open and can be forked, competing variants check this,
        though forking also fragments the commons, whose value depends on its scale. The commons might equally expose
        existing capture, since one spanning an industry reads each captured sector against the alternatives the
        wider trace records.
      </p>
      <p>
        <strong>Competition law</strong> restricts the exchange of information between competitors that can
        facilitate collusion, chiefly individual and recent data on prices, costs and
        quantities <Cite id="ec2023horizontal" />. In an open
        commons the limit lies close to where organisations would set it themselves, since none wants its own records
        shown openly, so each reads forecasts drawn from the pooled trace rather than one another&rsquo;s records. A
        step&rsquo;s forecast is read only by those who have executed it, and only once enough have done so that it
        reveals none of them.
      </p>
      <p>
        <strong>Equality</strong> is at risk where evaluation against a forecast ranks slower workers lower, among them
        disabled workers and those whose hours are shaped by caring responsibilities, since conditioning on
        descriptors can appear neutral while producing disparate impact. Comparing records by context makes such
        differences visible, and an agreed accommodation can enter as an attribute of the agent, so that the
        comparison conditions on it and works for the worker as well as against them, at the cost to privacy set out
        in Section 7.2. A record by step may also show where such a worker does best (Section 8.3). What is done about
        remaining differences is a matter for the parties and for law.
      </p>
    </>
  );
}
