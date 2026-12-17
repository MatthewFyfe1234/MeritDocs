import type { ReactNode } from 'react';
import { Cite, Figure } from '@/components/paper';

/** The comparison table's marks, drawn as in the companion SPD paper so they are the same size whatever the font. */
const glyph = (inner: ReactNode) => (
  <svg viewBox="0 0 10 10" width="0.75em" height="0.75em"
    style={{ display: 'inline-block', width: '0.75em', height: '0.75em', margin: 0, verticalAlign: '-0.05em' }}
    fill="none" stroke="currentColor" strokeWidth={1.2}>{inner}</svg>
);
const has = glyph(<circle cx={5} cy={5} r={4.2} fill="currentColor" />);
const part = glyph(<><circle cx={5} cy={5} r={4.2} /><path d="M5 0.8 A4.2 4.2 0 0 0 5 9.2 Z" fill="currentColor" stroke="none" /></>);

/** One row of the comparison table: marks given as a string, h for has, p for partial, . for absent. */
const Row = ({ name, marks }: { name: ReactNode; marks: string }) => (
  <tr>
    <td>{name}</td>
    {marks.split('').map((m, i) => <td key={i}>{m === 'h' ? has : m === 'p' ? part : null}</td>)}
  </tr>
);

export function RelatedWork() {
  return (
    <>
      <h2>Related work</h2>
      <p>
        <strong>Proxy-based coordination under multidimensional delivery.</strong> That paying against an observable
        proxy distorts effort away from what the proxy fails to capture is the central result of multitask agency
        theory <Cite id="holmstrom1991" />. Feltham and Xie <Cite id="feltham1994" /> sharpened it into a congruity
        condition, and it follows that as outcome dimensions enter the principal&rsquo;s valuation without a matching
        expansion of the measured signal, the signal grows less congruent with true value and the usable power of any
        incentive falls. Baker <Cite id={['baker1992', 'baker2002']} /> frames the same loss as the widening angle between a proxy and the value it stands in for. Barzel <Cite id="barzel1982" />,
        writing before the agency formalism, treats goods as bundles of attributes
        that are costly to measure, so that coarse proxy pricing dissipates value through sorting and through the
        suppression of unmeasured attributes, the closest precedent for the present argument. Faced with delivery on
        dimensions a single proxy cannot span, organisations have four well-studied responses, and the claim here is
        not that they fail but that each pays a price TBP avoids. Relational
        contracts <Cite id={['levin2003', 'bakergibbons2002']} /> substitute holistic subjective evaluation for an
        explicit formula, but depend on repeated interaction and a principal who can observe the whole, informal
        monitoring whose reach is bounded and which crosses firm boundaries only through costly negotiated
        transparency <Cite id="baiman2002" />. Professional norms and intrinsic
        motivation <Cite id={['benabou2006', 'akerlof2005']} /> carry the unmeasured dimensions where they are
        internalised, but can be crowded out by the proxies meant to
        reinforce them <Cite id={['deci1999', 'benabou2003']} />. Regulation-plus-audit decouples safety, environmental and provenance obligations from the
        incentive contract, enforcing them as thresholds policed by audit, at the cost of a separate monitoring
        apparatus for each dimension. And job design unbundles conflicting tasks across specialised
        roles <Cite id={['holmstrom1991', 'corts2007']} />, removing the conflict by separating the activities
        into silos. In TBP, steps stay linked by the products passed between them in a shared trace. The last two answer multidimensional misalignment by creating the information barriers the next
        strand identifies as its cause. TBP responds
        differently. It records each metric separately per step and leaves their weighting to the party making a
        selection, at the point of selection, so that each party weighs the recorded dimensions by its own valuation
        rather than by a single weighting fixed in advance by a contract. For recorded dimensions, the angle between
        measure and value is set by the party that holds the value. Unrecorded dimensions remain subject to the
        multitask problem (Section 6).
      </p>

      <p>
        <strong>Silos, measurement gaps and misalignment.</strong> That the organisational silo and the measurement gap are
        aspects of one phenomenon has been approached from both sides without being joined. On the incentive side,
        Bushman, Indjejikian and Smith <Cite id="bushman1995" /> show that as interdependence between units rises,
        optimal compensation retreats from local measures toward aggregate ones, so that individual contribution
        becomes less legible as the system grows more interconnected. On the side of organisational architecture,
        Alonso, Dessein and Matouschek <Cite id="alonso2008" /> model the silo as a friction in communication, and
        studies of supply relationships treat it as private information segmented at a
        boundary <Cite id="baiman2002" />. Both share the intuition that structural barriers to information produce
        localised measurement, but neither derives one from the other. Silos also multiply as work is divided. The gains from specialisation are limited by the cost of coordinating
        the parties it adds <Cite id="becker1992" />, and in construction, offsite manufacture reduces time on site
        by adding manufacturers, logistics providers and assemblers, each with its own boundary <Cite id="pan2007" />.
        Agency theory supplies the third side. Divergent interests between principal and agent cause a loss only where
        the agent&rsquo;s action cannot be observed, and with full observability a contract achieves the first-best
        despite them <Cite id="holmstrom1979" />. We take the silo, the measurement gap and misalignment to be one
        object, a restriction of what is observable to what lies within a boundary, seen from the side of structure,
        of information and of interest.
      </p>

      <p>
        <strong>Team production and the attribution problem.</strong> That contribution to joint production cannot
        be read off its output is an old problem in the theory of the firm. Alchian and
        Demsetz <Cite id="alchian1972" /> located the firm&rsquo;s origin in it. Where team output is not the sum of
        separable individual outputs, someone must meter inputs instead, and giving that monitor the residual claim
        is what makes the monitor diligent. The investor-owned firm is, on this reading, the standard answer to the
        attribution problem, solving it indirectly by monitoring and authority, the zone in which, for
        Coase <Cite id="coase1937" />, direction replaces exchange. Holmstr&ouml;m <Cite id="holmstrom1982" /> showed
        the cost of doing without that answer. A team that divides its own output among its members, with no
        outside residual claimant, cannot generally deter free-riding through the sharing rule alone. That is the
        formal shape of the cooperative&rsquo;s difficulty, which coordinates instead by shared values and
        socialisation, Ouchi&rsquo;s <Cite id="ouchi1980" /> clan. The cooperative literature records the
        consequences, in governance costs that rise as membership grows and diversifies <Cite id="hansmann1996" />, the
        relative rarity of worker-controlled firms <Cite id="dow2003" />, and the tendency of successful cooperatives
        to degenerate into conventional employers <Cite id="benner1984" />. Self-managing organisations meet the same
        limits from the other direction, removing hierarchy without a replacement for what it supplied <Cite id="lee2017" />.
        Across these, contribution is either attributed indirectly, through a monitor with authority, or carried
        informally, through mutual observation that does not scale. This paper proposes attributing it directly.
      </p>

      <p>
        <strong>Measurement and control of work.</strong> Recording data against the steps of a process is not new,
        and its history is a history of control. Taylor <Cite id="taylor1911" /> timed and decomposed each task so
        that management could prescribe the one best way to perform it, and Braverman <Cite id="braverman1974" /> read the
        same method as the transfer of process knowledge from worker to management. Edwards <Cite id="edwards1979" />{' '}
        placed it within a succession of forms of workplace control, simple, technical and bureaucratic. In each, the
        data belongs to management and flows one way. Scott <Cite id="scott1998" /> traces the same pattern in the
        state, where schemes that see only what can be recorded override the practical knowledge they leave out. Adler <Cite id="adler1993" /> found otherwise at NUMMI, where
        standardised work designed and revised by the workers themselves was experienced as enabling, and Adler and
        Borys <Cite id="adler1996" /> distinguish enabling formalisation, which helps workers master their tasks, from
        coercive formalisation, which enforces compliance. The alternative most organisations actually rely on is human
        evaluation, and its limits are well documented. Subjective assessment is open to favouritism and influence
        activity <Cite id={['prendergast1996', 'milgrom1988']} />, its criteria are rarely explicit and vary with the purposes of the
        rater <Cite id="murphy1995" />, and because it cannot be verified, it depends on the credibility of the
        evaluator <Cite id="bakergibbons1994" />. Evaluation against peers can
        also discourage cooperation, since helping a peer raises one&rsquo;s own
        benchmark <Cite id="lazear1989" />. Algorithmic management combines
        the two, evaluating from data at scale but with criteria hidden in the platform and the record owned by
        it <Cite id={['kellogg2020', 'rosenblat2016']} />. Across these, measurement of work has meant either precise
        data serving management or imprecise judgement serving no one reliably. TBP keeps the data and changes its
        criteria, which are explicit and held in common, and its ownership, which tends toward the worker it
        describes.
      </p>

      <p>
        <strong>Estimating and planning.</strong> Conventional planning forecasts time and material from standard
        rates set by work measurement <Cite id="kanawaty1992" />, published norms and estimators&rsquo; judgement.
        These are set once, aggregated across instances, and recorded without reference to who performed the work.
        TBP&rsquo;s forecast is conditioned on the descriptors of each instance, estimated jointly with the effects of
        the resources involved, and reconciled as records accumulate. Forecasts built from a project&rsquo;s own
        particulars, the inside view, are systematically optimistic, and the remedy proposed is the outside view, the
        distribution of outcomes among similar past cases <Cite id="kahneman1993" />, developed as reference class
        forecasting <Cite id="flyvbjerg2006" />. TBP&rsquo;s forecast is an outside view, conditioned on descriptors
        and drawn from pooled records.
      </p>

      <p>
        <strong>Records and event logs.</strong> The record resembles the resource&ndash;event&ndash;agent model of
        accounting <Cite id="mccarthy1982" />, which ties each economic event to the resources and agents involved.
        Enterprise resource planning shares such records across units and organisations, but as transactions, what
        was done and consumed, not as contributions to a result. Valueflows extends that model with recipes, which link the specification of an output to the processes and
        inputs that produce it <Cite id="valueflows" />. Process mining derives the process that delivered each case
        from an event log <Cite id="vanderaalst2016" />, and predictive process monitoring forecasts the time and
        outcome of running cases from their attributes <Cite id="marquez2018" />. What TBP adds is attribution. It
        estimates the effects of agent, tool and material jointly, each net of the others, against a forecast
        conditioned on the descriptors of the specification, and pools these records across organisations in a
        commons. Estimating the effects of agents and resources jointly from records of who worked with what has the
        structure of separating worker and firm effects in labour economics <Cite id="abowd1999" />, which is
        identified through workers moving between firms. Where such moves are few, estimates of the variance of
        effects are biased <Cite id="andrews2008" />, a bias that leave-out estimation corrects <Cite id="kline2020" />.
        Open-source development is the nearest existing case of records of whose work went where, visible beyond the
        organisation. Developers judge unfamiliar contributors from their activity traces <Cite id="marlow2013" />,
        but a record built from commits misses work such as finding bugs and managing the
        community <Cite id="young2021" />.
      </p>

      <p>
        <strong>Coordination.</strong> Coordination theory treats coordination as the management of dependencies
        between activities, among them resources shared between activities and the flow of one activity&rsquo;s output
        to another, which must be usable by the activity that receives it <Cite id="malone1994" />.
        Thompson <Cite id="thompson1967" /> distinguishes pooled, sequential and reciprocal interdependence, with the
        cost of coordination rising in that order. TBP measures these dependencies rather than managing them.
        Resources shared between steps are what connect records and allow effects to be separated, and an output
        received as an input carries its effect on usability back to the step that produced it. Coordination
        mechanisms work by providing accountability, predictability and common
        understanding <Cite id="okhuysen2009" />, and the trace supplies each across boundaries, accountability through
        attribution, predictability through the forecast, and common understanding through the process held in
        common. The MIT Process Handbook catalogued generic processes in a repository shared across
        organisations <Cite id="malone1999" />, the closest precedent for a process commons, though it records
        processes and not their execution.
      </p>

      <p>
        <strong>Commons and shared data.</strong> The process commons draws on several bodies of work.
        Ostrom <Cite id="ostrom1990" /> showed that shared resources can be governed by those who use them, without
        central authority or private ownership, under conditions she set out as design principles, and Hess and
        Ostrom <Cite id="hess2007" /> extended the analysis to knowledge held in common. Benkler <Cite id="benkler2002" /> identifies
        commons-based peer production as a mode of production alongside markets and firms, coordinated by neither
        price nor managerial command. Data commons, data
        cooperatives and data trusts pool data on behalf of those they describe <Cite id={['hardjono2019', 'delacroix2019']} />. Network effects explain why
        a shared resource gains value with each participant <Cite id="katz1985" />, and data network effects why this
        holds for pooled data in particular <Cite id="gregory2021" />. Industries already maintain shared definitions
        of work, in classification systems and standard methods of measurement <Cite id={['iso12006', 'nrm2021']} />.
      </p>
      <p>
        Networks that are conventionally separate, of organisations and their suppliers, of workers and employers, of
        clients and suppliers and of tools, materials and training, become projections of a single trace, since each
        record links an agent, its tools and materials, a step and a product. A record added to the trace therefore
        adds to each of these networks at once. Applied to a process commons, the network effect is that of a single
        network whose nodes are agents of every scale, workers, teams, organisations and clients, linked by the steps
        and products they share. Each node that joins adds records against which others forecast, compare and select,
        connects the tools and materials it shares with others so that their effects separate more cleanly, and reads
        from a record it would otherwise establish at each boundary. Products that share a node of their
        specifications link the same steps across organisations, so forecasts improve with the number of products as
        well as the number of executions <Cite id="bajari2019" />. Because clients select on the trace, organisations
        gain from being in it, and their participation makes the comparison more valuable to
        clients <Cite id="rochet2003" />. Disclosure adds a further force. Where buyers can see that quality is
        disclosed, a seller who withholds it is taken to be hiding poor quality, so disclosure unravels toward
        full participation <Cite id={['grossman1981', 'milgrom1981']} />. Once clients select on the trace, absence
        from it becomes a negative signal. Sellers who gain most from opacity, as with credence
        goods <Cite id="darby1973" />, can be expected to resist longest. Forecast accuracy for any one step tends to a limit, but the links, and the
        comparisons they support, grow with every node, so the commons is drawn toward the scale of its operational
        domain. Commons may coexist where their processes differ, but parties executing the same steps
        gain from recording against the same definitions. What the process commons adds is attribution. It pools
        execution data recorded against a shared process, so that what is held in common is a measure of who
        contributed what, not only data.
      </p>

      <p>
        <strong>Portability of records.</strong> Workers gain from records they can carry, since a portable record
        improves their outside options. Employers gain from portable records as hirers, through lower screening and
        recruitment costs, but lose as incumbents, since private knowledge of their workers gives them bargaining
        power <Cite id="greenwald1986" /> and protects their investment in training <Cite id="acemoglu1998" />. Each
        employer would prefer other employers&rsquo; records to be portable but not its own. Credit reporting resolves
        the same problem, since lenders gain access to pooled records only by contributing their
        own <Cite id={['pagano1993', 'jappelli2002']} />. Lenders may, however, share only default information,
        keeping what they know of good borrowers <Cite id="padilla2000" />, and the employer&rsquo;s equivalent is to
        share records of poor performance and keep those of good. A record the worker co-owns answers this, since the
        evaluation is computed in the commons rather than held by the employer, and the worker can present the
        positive record themselves. Where a process commons spans organisations and access is conditional on
        contribution, the same resolution leads employers to pool their records. Pooling does not by itself give
        workers ownership, since in credit reporting the records belong to lenders and bureaus. Three further
        conditions extend it to the worker. A record reduces the risk of employing the worker it describes, as a credit
        history lowers a borrower&rsquo;s cost of borrowing, so it is an asset to whoever can present it. A complete
        and accurate trace depends on the worker&rsquo;s cooperation, so a commons that excludes workers from
        ownership records worse data. And records of a worker&rsquo;s performance are personal data, to which the
        worker already has rights of access and portability, in the EU and UK, over the records of their deliveries, though not
        necessarily over evaluations derived from them <Cite id={['gdpr2016', 'wp29portability2017']} />.
        Evaluations computed in a commons the worker co-owns are no longer the employer&rsquo;s private inference.
        Together these favour shared ownership of the trace by worker and employer.
      </p>

      <p>
        <strong>Stigmergy.</strong> Stigmergy is coordination in which agents act on and modify a shared medium and
        are guided by the traces others leave in it, without direct communication between
        them <Cite id={['grasse1959', 'heylighen2016a', 'heylighen2016b']} />. Heylighen&rsquo;s synthesis treats
        stigmergy as a general coordination mechanism spanning insects and software. Here the medium is the process and its
        trace, and what the present account adds is attribution. Where Heylighen&rsquo;s trace records that work was done, the trace here records whose work
        produced which outcome, which makes the trace a basis for selection. The trace
        informs and the agents decide, which distinguishes stigmergy from central direction, algorithmic or
        otherwise. The trace is also a means of aggregating knowledge dispersed among those doing the work, the
        problem Hayek <Cite id="hayek1945" /> assigned to the price system. Unlike a price, it does not compress that
        knowledge into a single signal, which leaves each party the weighing that a price would do for it.
      </p>

      <p>
        Table 1 compares prior approaches to judging and recording contribution.
      </p>
      <Figure table caption={<>Prior approaches against features of evaluation, of the record and of decision and improvement. {has} has the feature, {part} a partial form of it, blank absent. Marks record what each approach provides by design, not what has been shown to work.</>}>
        <table className="paper-table-rotated groups-444">
          <thead>
            <tr>
              <th rowSpan={2}>Approach</th>
              <th colSpan={4}>Evaluation</th>
              <th colSpan={4}>Record</th>
              <th colSpan={4}>Decision and improvement</th>
            </tr>
            <tr>
              <th><span>Attributed<br />to the agent</span></th>
              <th><span>Net of tools<br />and materials</span></th>
              <th><span>Forecast from<br />descriptors</span></th>
              <th><span>Several metrics,<br />explicit weights</span></th>
              <th><span>Per step and<br />execution</span></th>
              <th><span>Pooled across<br />organisations</span></th>
              <th><span>Portable or<br />co-owned</span></th>
              <th><span>Independent of<br />own account</span></th>
              <th><span>Parties<br />decide</span></th>
              <th><span>Eligibility by<br />explicit rule</span></th>
              <th><span>Work<br />self-selected</span></th>
              <th><span>Improvement<br />credited</span></th>
            </tr>
          </thead>
          <tbody>
            <Row name="Supervisor appraisal" marks="p......p...p" />
            <Row name="Peer and cooperative assessment" marks="p.........pp" />
            <Row name="Relational contracts" marks="p......p...p" />
            <Row name="Work measurement and standard rates" marks="..p.hp.h...." />
            <Row name="Piece rates" marks="h.p.h..h...." />
            <Row name="Algorithmic management" marks="h.pph..h.pp." />
            <Row name="Platform ratings and reputation" marks="h...h...hpp." />
            <Row name="Value-added models" marks="hphppp.hpp.." />
            <Row name="Credit reporting" marks="h.ppphphh..." />
            <Row name="Open-source contribution records" marks="h...phhhhphp" />
            <Row name="REA and ERP records" marks="p...hp.h...." />
            <Row name="Process mining and predictive monitoring" marks="p.hph..h.p.." />
            <Row name="MIT Process Handbook" marks=".....p......" />
            <Row name={<strong>TBP</strong>} marks="hhhhhhphhhhh" />
          </tbody>
        </table>
      </Figure>
    </>
  );
}
