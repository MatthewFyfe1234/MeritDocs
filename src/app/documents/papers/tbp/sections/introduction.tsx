import { Cite, Figure } from '@/components/paper';
import { BoundaryCostFigure } from '../figures';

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
        evaluation, so the gaps persist.
      </p>
      <Figure caption={<>Boundary costs in the United States economy, 2025. A unit of cost paid by the client, in bands ordered from the client to the work. Between client and organisation, governance (legislation, regulation, courts, police and tax collection) <Cite id="bea2026government" />, the value added of trade, finance, insurance and real estate as a share of gross domestic product, less the imputed rent of owner-occupied housing <Cite id={['bea2026', 'bea2026housing']} />, of which only a share is boundary work, and freight (the transport and storage of goods) <Cite id="bea2026" />. The organisation, the remainder, divided in proportion to pay by occupation in the industries other than trade, finance, insurance, real estate and transport <Cite id="bls2026" />: services and sales (business, financial, legal, computing, office and sales occupations), management, and the work itself (all other occupations). The lower dimension sums the bands before the work.</>}>
        <BoundaryCostFigure />
      </Figure>
      <p>
        The challenges each party faces are rooted in the limited visibility and comparability of work across
        the boundaries that divide it. Organisational research describes a barrier to
        information between units as the silo. Agency theory describes divergent interests between parties as
        misalignment. Incentive theory describes the distance between what is measured and what is valued as the
        measurement gap. These issues can each be seen as a
        consequence of limited visibility and comparability.
        Where work cannot be seen or compared, the boundary becomes a silo, divergent interests go unchecked, and what
        is measured departs from what is valued. The more parties and stages a product&rsquo;s delivery is divided
        among, the more boundaries it crosses. Boundaries also run within organisations, between departments, teams
        and individual workers. Attempts to close these gaps have largely worked within the organisation, through supervision,
        performance management and algorithmic management, and have measured the worker on the
        organisation&rsquo;s behalf, recording activity rather than contribution, often as a means of control.
      </p>
      <p>
        Trace-Based Production (TBP) records execution against the
        defined <em>steps</em> of a <em>process</em>, held as a commons. Held within one organisation, the commons brings
        benefits there; open to all parties, it addresses the challenges set out above. The work is then visible across the boundaries that divide it, and
        comparable across the <em>agents</em>, <em>tools</em> and <em>materials</em> involved. From this, stigmergic coordination can emerge from
        the <em>trace</em> itself, as agents select and improve their work by reading it rather than by instruction, reducing
        the work of those who allocate and supervise it. In principle, the method bears on a substantial share of the
        cost between client and production (Figure 1), as well as on production itself.
      </p>
      <p>
        Because each participant adds to the commons and draws from it, its value grows with the number of
        participants, a network effect by which even a self-employed individual can draw on enough data to forecast,
        compare and improve, and which draws the commons toward all who do the work its steps describe. Ownership of
        delivery records tends toward sharing as the commons spans organisations, as each side comes to choose the
        other on records rather than claims. Employers gain lower costs of selection and onboarding, and workers the
        freedom to take their records elsewhere, so organisations retain workers through the conditions they provide,
        and matching improves. Clients likewise choose organisations on their records, and those who supply or govern
        production read the effect of what they supply or govern, net of the others.
      </p>
      <p>
        <span className="paper-unchecked">Delivering value and demonstrating it become a single act, and
        identifying value becomes a reading of the trace rather than an evaluation of claims. The trace supports
        proportionate compensation and ground-sourced <em>innovation</em>, so those who improve how work is delivered,
        including the commons itself, can be rewarded for it. We argue that the
        approach, though simple, addresses the shared cause of these challenges, and with it problems long recognised
        in existing organisational structures, including the confinement of cooperative organisation to small scale
        and the use of measurement to control, rather than credit, those it measures.</span>
      </p>
      <p>
        We explore these principles through the simplest possible case, with the parties defined relative to the product. TBP requires that execution is recorded, which agent performed which step, with which tools and
        materials. Recording may draw on any combination of manual, telemetric and document-based sources, and lies outside the model, as do implementation and the
        wider functions of a production platform. Attribution lies within the model. Using these <em>records</em>, it
        separates the contributions of agent, tool and material on each <em>metric</em> recorded, provided they are connected
        through shared records across executions and the <em>descriptors</em> capture what the choice of work depends on
        (Sections 4 and 6). A <em>score</em> combines an agent&rsquo;s contributions across metrics with explicit weights, so
        evaluation does not rest on a single measure. A companion paper provides a foundation for extending the model to complex production. The contribution is theoretical, and empirical validation is left to further work. TBP specifies a
        set of levers and the constraints on them, not a single tuned configuration. Which settings produce the
        intended outcomes is an empirical question, which the commons is designed to answer.
      </p>
      <p>
        Section 2 sets out the motivation, and Section 3 reviews related work. Section 4 gives the model, and Section
        5 works two examples. Section 6 states its boundary conditions and Section 7 its implications, and Section 8
        concludes.
      </p>
    </>
  );
}
