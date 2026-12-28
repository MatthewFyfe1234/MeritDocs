import { Cite, Figure } from '@/components/paper';
import { BoundaryCostFigure, RecordReadingFigure } from '../figures';

export function Introduction() {
  return (
    <>
      <h2>Introduction</h2>
      <p>
        In production, the parties to a product, including the client, the worker, the organisation and the public, each
        lack a reliable means of identifying, delivering or demonstrating value. Selection, reward and improvement all depend on these functions, and to the
        extent they fall short, the space for misalignment and gaming grows.
      </p>
      <p>
        For the client, what is delivered, and its provenance, cannot be reliably
        verified or compared across suppliers. For the worker, their performance cannot be
        reliably known, so neither their value, nor their impact through teaching or improving how work is done, can be demonstrated
        to existing or prospective employers. Thus it pays to hoard differentiating knowledge, at a cost to the
        organisation and the client. For the organisation, the contribution of
        its workers, tools and materials cannot be reliably attributed, so work cannot be allocated, rewarded or
        improved on that basis, and its performance relative to other organisations cannot be demonstrated to clients or prospective
        workers. For regulators, acting for the public, the effects of production, such as carbon and safety risk,
        cannot be attributed to the work or organisations that cause them, so regulation acts on claims, targets,
        averages and procedures instead. Those who contribute
        indirectly, such as toolmakers, material manufacturers and educators, face the same challenges in relation to
        the work their contributions serve. For each party, what is delivered cannot be compared against clear
        criteria.
      </p>
      <p>
        Considerable economic activity is spent making and evaluating claims across the boundaries between these parties, in procurement,
        marketing, recruitment, appraisal, audit, certification and insurance. The
        choices they inform carry further cost. Each of these activities seeks to bridge a single boundary, largely by the same subjective
        evaluation, so the effort is duplicated and the gaps persist.
      </p>
      <Figure caption={<>Boundary costs in the United States economy, 2025. A unit of cost paid by the client, in bands ordered from the client to the work. Between client and organisation, governance (legislation, regulation, courts, police and tax collection) <Cite id="bea2026government" />, the value added of trade, finance, insurance and real estate as a share of gross domestic product, less the imputed rent of owner-occupied housing <Cite id={['bea2026', 'bea2026housing']} />, of which only a share is boundary work, and freight (the transport and storage of goods) <Cite id="bea2026" />. The organisation, the remainder, divided in proportion to pay by occupation in the industries other than trade, finance, insurance, real estate and transport <Cite id="bls2026" />: services and sales (business, financial, legal, computing, office and sales occupations), management, and the work itself (all other occupations). The lower dimension sums the bands before the work.</>}>
        <BoundaryCostFigure />
      </Figure>
      <p>
        The challenges each party faces are rooted in the limited visibility and comparability of work across
        the boundaries that divide it. Organisational research describes a barrier to
        information between units as the silo. Agency theory describes divergent interests between parties as
        misalignment. Incentive theory describes the distance between what is measured and what is valued as the
        measurement gap. <span className="paper-todo">The silo and the measurement gap are consequences of limited
        visibility and comparability, and misalignment follows from them, since the loss from divergent interests
        arises where actions cannot be observed. Where work cannot be seen or compared, the boundary becomes a silo,
        what is measured departs from what is valued, and divergent interests go unchecked.</span> The more parties and stages a product&rsquo;s delivery is divided
        among, the more boundaries it crosses. Boundaries also run within organisations, between departments, teams
        and individual workers. Attempts to close these gaps have largely worked within the organisation, through supervision,
        performance management and algorithmic management, and have measured the worker on the
        organisation&rsquo;s behalf, recording activity rather than contribution, often as a means of control.
      </p>
      <p>
        Trace-Based Production (TBP) records execution against the
        defined <em>steps</em> of a <em>process</em>, held as a commons. Held within one organisation, the commons brings
        benefits there; open to all parties, it addresses the challenges set out above. The work is then visible across the boundaries that divide it, and
        comparable across alternative <em>agents</em>, <em>tools</em> and <em>materials</em>, as well as before and
        after an <em>innovation</em> is adopted or a skill is learned. From this, stigmergic coordination can emerge from
        the <em>trace</em> itself, as agents self-select and improve their work by reading it rather than by instruction, reducing
        the work of those who allocate and supervise it. In principle, the method bears on a substantial share of the
        cost between client and production (Figure 1), as well as on production itself.
      </p>
      <Figure caption="Who reads whose record. Each boundary is the edge two parties share, and each arrow points to the party that reads across it. The client, the regulator and the workers read the organisations' aggregated records, and the organisations read the workers' and the client's.">
        <RecordReadingFigure />
      </Figure>
      <p>
        Because each participant adds to the commons and draws from it, its value grows with the number of
        participants, a network effect by which even a self-employed individual can draw on enough data to forecast,
        compare and improve, and which draws the commons toward all who do the work its steps describe. Ownership of
        delivery records tends toward sharing as the commons spans organisations, as each side comes to choose the
        other on records rather than claims. Employers gain lower costs of selection and onboarding, and workers the
        freedom to move, as they can give any employer access to their record. Organisations then retain workers
        through the conditions they provide, and matching improves. Clients likewise choose organisations on their records, and those who supply or govern
        production read the effect of what they supply or govern, net of the others.
      </p>
      <p>
        The same trace that lets agents coordinate their work, and parties choose one another, means that delivering
        value and demonstrating it become a single act, and identifying value becomes a reading of the trace rather
        than an evaluation of claims. What can be demonstrated can be rewarded, and once reward is linked to attributed
        performance, the misalignment between the parties largely resolves itself. We argue that this simple approach
        addresses the limited visibility and comparability behind the challenges at each boundary, and with them
        problems long recognised in existing organisational structures, including the confinement of cooperative
        organisation to small scale and the use of measurement to control, rather than credit, those it measures.
      </p>
      <p>
        As a minimum, TBP requires a <em>record</em> of which agent performed which step, and for which product. This may be as simple as a
        digital record of who took on a piece of work and the document they submitted on completing it, which also
        gives the time taken. Where <em>context</em> is also recorded, such as the tools and materials used or
        the time of day, the model can separate the contribution of each to the <em>metrics</em> recorded, such as
        time, carbon and material use. <em>Priorities</em> weigh an agent&rsquo;s contributions across metrics, so
        evaluation need not rest on a single measure.{' '}
        <span className="paper-todo">Capture increasingly extends to telemetry from the tools
        themselves, such as the on-board computers of trucks <Cite id="bakerhubbard2004" />,</span> but
        how records are captured lies outside the model, as do implementation and the wider functions of a production
        platform.
      </p>
      <p>
        We explore these principles through the simplest possible case, with the parties defined relative to the
        product. A companion paper provides a foundation for extending the model to complex production. <span className="paper-todo">The needs and processes drawn in the
        examples, a round of tea and a crop cycle, are illustrative: the model formalises a single step, and how needs
        and processes are structured is left to the companion paper.</span> <span className="paper-todo">We evaluate attribution on existing records from several domains. The propositions depend on a commons in use, and testing them is left to further work.</span> TBP specifies a
        set of levers and the constraints on them, not a single tuned configuration. Which settings produce the
        intended outcomes is an empirical question, and one the trace itself can help to answer.
      </p>
      <p>
        Section 2 sets out the motivation, and Section 3 reviews related work. Section 4 gives the model,
        Section 5 its propositions, and Section 6 works an example. Section 7 states its boundary conditions and
        Section 8 its implications, and Section 9 concludes.
      </p>
    </>
  );
}
