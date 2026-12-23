import { Cite, Figure } from '@/components/paper';
import { MarkTable, has, part } from '../../components/marks';

export function RelatedWork() {
  return (
    <>
      <h2>Related work</h2>
      {/* Subsections follow the title's words; names provisional. */}
      <h3>Production</h3>
      <p>
        The paper&rsquo;s concepts of attribution respond largely to the problem of team production set out by
        Alchian and Demsetz <Cite id="alchian1972" />, where individual contributions to joint output cannot be separated, so
        the firm attributes them indirectly, through a monitor who holds the residual claim. The case for central
        monitoring rests in part on the cost of attribution, which records can bring below the cost of the monitor. That bears on one reason for the firm, which also
        rests on the cost of contracting through the market <Cite id="coase1937" /> and on investments specific to a
        relationship, which expose each party to hold-up <Cite id="williamson1985" />.
      </p>
      <p>
        <strong>Scaling without a monitor</strong> has limits, evident in worker-owned cooperatives and in firms that
        remove managerial hierarchy. As a group grows, each member&rsquo;s contribution becomes harder to observe, so
        free-riding rises <Cite id="olson1965" />, and a team that divides its own output among its members cannot
        generally deter it through the sharing rule alone <Cite id="holmstrom1982" />. The higher-ability members of
        cooperatives are the most likely to leave, since pay is compressed relative to
        contribution <Cite id="burdin2014" />, and successful cooperatives tend to become conventional
        employers <Cite id="benner1984" />. Firms that remove managerial hierarchy struggle to allocate work and hold
        members to account <Cite id="lee2017" />. In TBP, contribution is attributed from the trace, which does not
        weaken with size.
      </p>

      <p className="paper-todo">
        <strong>Paying against a proxy</strong> distorts effort away from what the proxy fails to capture, the central
        result of multitask agency theory <Cite id="holmstrom1991" />, framed by
        Baker <Cite id={['baker1992', 'baker2002']} /> as the angle between a proxy and the value it stands in for.
        Barzel <Cite id="barzel1982" />, writing before the agency formalism, treats goods as bundles of attributes
        that are costly to measure, so that coarse proxy pricing dissipates value through sorting and through the
        suppression of unmeasured attributes, the closest precedent for this paper. Organisations meet delivery on
        dimensions a single proxy cannot span in four well-studied ways, each at a price: relational
        contracts <Cite id={['levin2003', 'bakergibbons2002']} />, which depend on repeated interaction and a
        principal who can observe the whole; professional norms and intrinsic
        motivation <Cite id={['benabou2006', 'akerlof2005']} />, which the proxies meant to reinforce them can crowd
        out <Cite id={['deci1999', 'benabou2003']} />; regulation and audit, with a separate monitoring apparatus for
        each obligation; and job design, which separates conflicting tasks into specialised
        roles <Cite id={['holmstrom1991', 'corts2007']} />, at the cost of the silos taken up below. In TBP each
        recorded metric is weighed by the party making the selection, so the angle between measure and value is set
        by the party that holds the value.
      </p>
      <p>
        <strong>Claims</strong> pass in each direction at every boundary. Where quality cannot be observed, those
        choosing pay for the average and the better withdraw, whether sellers of goods <Cite id="akerlof1970" /> or
        firms and workers seeking one another <Cite id="bac2002" />, and some quality cannot be verified even
        afterwards <Cite id="darby1973" />. A claim informs only while it is costlier to make falsely than truly, as
        education signals ability to employers <Cite id="spence1973" />. A check on a claim fails where the party
        checked pays for it, as auditors chosen and paid by polluting plants reported them as just meeting the limit
        when they did not <Cite id="duflo2013" />. Where disclosure can be verified, withholding is read as poor
        quality, so disclosure unravels <Cite id={['grossman1981', 'milgrom1981']} />. In TBP, a shared record
        replaces the claim and makes disclosure verifiable.
      </p>

      <p>
        <strong>The silo, the measurement gap and misalignment</strong> are each studied in their own literature. As
        interdependence between business units rises, the pay of their managers retreats from local measures toward
        aggregate ones, so individual contribution becomes less legible as the system grows more
        connected <Cite id="bushman1995" />. The silo has been modelled as a friction in
        communication <Cite id="alonso2008" />, and studies of supply relationships treat it as private information
        segmented at a boundary <Cite id="baiman2002" />.{' '}
        <span className="paper-todo">
          Open-book accounting opens a supplier&rsquo;s costs to its buyer, to cut cost and build trust, but it runs
          one way, covers costs rather than the work, and often fails <Cite id="kajuter2005" />. Between partners in
          an alliance, learning together needs each to be open, while each gains more by learning from the other
          than by teaching it <Cite id="larsson1998" />.
        </span>{' '}
        The loss from divergent interests between principal and
        agent arises from the agent&rsquo;s action being unobservable, and with full observability a contract
        achieves the first best despite them <Cite id="holmstrom1979" />. In TBP, the trace is read on both sides
        of every boundary, so one record addresses the silo, the measurement gap and misalignment together.
      </p>

      <p>
        <strong>Measuring work</strong> step by step has historically served management&rsquo;s control of workers.
        Taylor timed and broke down each task so that management could prescribe &lsquo;the one best way&rsquo; to do
        it <Cite id="taylor1911" />, and Braverman read this as taking knowledge of the work from workers and giving
        it to management <Cite id="braverman1974" />. Edwards placed it among successive forms of workplace control
        (simple, technical and bureaucratic) <Cite id="edwards1979" />. In each, the data is gathered from workers and
        held by management. Scott finds the same in the state, where schemes that see only what can be recorded
        override the practical knowledge they leave out <Cite id="scott1998" />. At NUMMI, Adler found the opposite:
        workers designed and revised their own standardised work, and found it enabling <Cite id="adler1993" />.
        Adler and Borys distinguish rules that help workers master their tasks (enabling) from rules that enforce
        compliance (coercive) <Cite id="adler1996" />. Most organisations rely instead on human evaluation. It is open
        to favouritism and to lobbying of the evaluator <Cite id={['prendergast1996', 'milgrom1988']} />, its criteria
        are rarely explicit and vary with the purposes of the rater <Cite id="murphy1995" />, and because it cannot be
        verified, it is only as credible as the evaluator <Cite id="bakergibbons1994" />. Evaluation against peers can
        discourage cooperation, since helping a peer raises the standard one is judged
        against <Cite id="lazear1989" />. Algorithmic management combines the two: it evaluates from data at scale,
        but its criteria are hidden in the platform, which also owns the record{' '}
        <Cite id={['kellogg2020', 'rosenblat2016']} />. In TBP, work is still recorded step by step, but the criteria
        for judging it are stated openly and shared by every party that records against the process.
      </p>

      <p>
        <strong>Forecasting</strong> work conventionally uses standard rates from work
        measurement <Cite id="kanawaty1992" />, published norms and estimators&rsquo; judgement. These are set once,
        averaged across jobs, and recorded without reference to who did the work, with which tools and materials, or
        in what conditions. Forecasts built from a project&rsquo;s own details (&lsquo;the inside view&rsquo;) are
        systematically optimistic, and the proposed remedy is &lsquo;the outside view&rsquo;: the spread of outcomes among similar past
        cases <Cite id="kahneman1993" />, developed as reference class forecasting <Cite id="flyvbjerg2006" />. In
        TBP, the forecast is also an outside view, but it is drawn from pooled records of each step and adjusted for
        the details of the job and for who does it, with which tools and materials, and in what conditions.
      </p>

      <h3>Trace</h3>
      <p className="paper-todo">
        The paper follows Heylighen&rsquo;s definition of stigmergy{' '}
        <Cite id={['grasse1959', 'heylighen2016a', 'heylighen2016b']} />, coordination through traces left in a shared
        medium, which his synthesis treats as a general mechanism spanning insects and software. Attributed, the trace becomes a
        basis for evaluating and selecting those who do the work, across organisations, and not only for coordinating
        them.
      </p>
      <p>
        <strong>Attribution from records</strong> builds on accounting and labour economics. The
        resource&ndash;event&ndash;agent model of accounting ties each economic event to the resources and agents
        involved <Cite id="mccarthy1982" />. Enterprise resource planning shares such records across the units of
        an organisation, but as transactions (what was done and consumed), not as contributions to a result. Labour
        economics separates the effects of workers and firms from records of who worked where{' '}
        <Cite id="abowd1999" />, which works only as far as workers move between firms, with a leave-out correction
        for the bias where few move <Cite id="kline2020" />. Open-source development keeps records of whose work went
        where that are visible beyond the organisation: developers judge unfamiliar contributors from their
        activity <Cite id="marlow2013" />, but a record built from code commits misses work such as finding bugs and
        managing the community <Cite id="young2021" />. In TBP, the effects of agent, tool and material are
        estimated together, each net of the others, against a forecast that allows for the details of each job, from
        records pooled across organisations.
      </p>

      <p>
        <strong>Coordination</strong> is the management of dependencies between activities, such as the resources they
        share and the output one passes to another, which must be usable by the activity that
        receives it <Cite id="malone1994" />. Thompson distinguishes pooled, sequential and reciprocal interdependence,
        with the cost of coordinating them rising in that order <Cite id="thompson1967" />. Coordination mechanisms work
        by providing accountability, predictability and common understanding <Cite id="okhuysen2009" />. In TBP, the
        trace supports each mechanism across boundaries: attribution provides accountability, the forecast
        predictability, and the shared process common understanding.
      </p>
      <p>
        <strong>Eligibility</strong> to do a job is decided by occupational licensing, which sets who may do it
        without directing how it is done. Licensing and government certification, usually granted on a one-time test,
        together cover about a third of employees in the United States <Cite id="kleiner2013" />. Verifiable credentials let such qualifications be presented and checked without
        contacting their issuer <Cite id="w3c2025vc" />. In TBP, eligibility rests partly on what an agent, tool or
        material holds before the trace bears on it, such as a qualification, an inspection or a certificate, and
        partly on stated criteria applied to what the trace records of it.
      </p>
      <p>
        <strong>Self-selected work</strong> is practised in construction, where the Last Planner System has those
        doing the work commit to tasks that are ready, on their own judgement, and tracks the share of commitments
        kept <Cite id="ballard2000" />. In agile software teams, developers assign themselves tasks on
        informal and individually varying preferences, with their expertise entering only as they assess it
        themselves <Cite id="masood2021" />. In TBP, eligible agents self-select against the forecast, on their record
        rather than their own assessment.
      </p>
      <p className="paper-todo">
        <strong>Crediting improvement.</strong> Improvements stall where pay cannot credit those who bear their
        cost <Cite id="atkin2017" />. Where the record shows what is achievable, workers may withhold output to avoid
        rates being cut <Cite id={['gibbons1987', 'roy1952', 'bouwens2011']} />. A gain built on an earlier one
        raises the question of how it is shared along the chain, as with cumulative innovation under
        patents <Cite id="scotchmer1991" />. Best practice that competitors can copy brings absolute improvement to
        all and relative improvement to none <Cite id="porter1996" />.
      </p>
      <p className="paper-todo">
        <strong>Crediting contributions from records</strong> has been tried in online and cooperative projects.
        SourceCred builds a graph of a project&rsquo;s contributions and contributors, and ranks them with a variant of
        PageRank to distribute credit <Cite id="miyazono2020" />. Distributed cooperative organisations track pro bono,
        paid and care work as separate streams of value, down to the hours spent on care <Cite id="troncoso2019" />. In
        TBP, a contribution is credited by its measured effect on the executions that use it.
      </p>
      <p className="paper-todo">
        <strong>Records in alternative economies</strong> have been proposed before. Project Cybersyn, in Allende&rsquo;s
        Chile, built a network to carry economic data rapidly between the government and the factory floor, to
        regulate the nationalised sector <Cite id="medina2006" />. Cockshott and Cottrell propose computing the labour
        content of goods and paying workers in labour tokens for the hours they work <Cite id="cockshott1993" />. In
        participatory economics, pay follows effort as judged by one&rsquo;s workmates, and worker councils balance
        jobs for desirability and empowerment <Cite id="hahnel2016" />. In TBP, the record is of the contribution of
        each agent, tool and material at each step, rather than of hours or of effort judged by peers, and every party
        reads it, not a planner alone.
      </p>

      <p className="paper-todo">
        <strong>Commons governance.</strong> The process commons draws on several bodies of work.
        Ostrom <Cite id="ostrom1990" /> showed that shared resources can be governed by those who use them, without
        central authority or private ownership, under conditions she set out as design principles, and Hess and
        Ostrom <Cite id="hess2007" /> extended the analysis to knowledge held in common. Benkler <Cite id="benkler2002" /> identifies
        &lsquo;commons-based peer production&rsquo; as a mode of production alongside markets and firms, coordinated by neither
        price nor managerial command. Data commons, data
        cooperatives and data trusts pool data on behalf of those they describe <Cite id={['hardjono2019', 'delacroix2019']} />. Industries already maintain shared definitions
        of work, in classification systems and standard methods of measurement <Cite id={['iso12006', 'nrm2021']} />.
        The MIT Process Handbook catalogued generic processes in a repository shared across
        organisations <Cite id="malone1999" />, the closest precedent for a process commons, though it records
        processes and not their execution.
      </p>
      <p className="paper-todo">
        <strong>Network effects.</strong> A shared resource gains value with each participant <Cite id="katz1985" />,
        pooled data in particular <Cite id="gregory2021" />, and where several sides gain from one another, each
        side&rsquo;s participation raises the value to the rest <Cite id="rochet2003" />. Section 8.2 sets out the
        network effect of a process commons.
      </p>

      <p className="paper-todo">
        <strong>Ownership of records</strong> divides workers and employers: a portable record improves a worker&rsquo;s
        outside options, while private knowledge of their workers gives employers bargaining
        power <Cite id="greenwald1986" /> and protects their investment in training <Cite id="acemoglu1998" />. Records
        also carry poorly between employers. Firms rate their workers in different ways, so that ratings rise with
        experience in some firms and fall in others <Cite id="frederiksen2017" />, and each firm weighs general skills
        in its own proportions <Cite id="lazear2009" />. Credit reporting pools records among competing lenders, each
        gaining access only by contributing its own <Cite id={['pagano1993', 'jappelli2000', 'jappelli2002']} />,
        though lenders may share only default information and keep what they know of good
        borrowers <Cite id="padilla2000" />. Workers in the EU and UK have rights of access to records of their work
        and to carry them elsewhere, though not necessarily to evaluations derived from
        them <Cite id={['gdpr2016', 'wp29portability2017']} />. In TBP, every employer&rsquo;s records are made against
        the same steps, and the score used for eligibility is held in the commons rather than by any one employer.
      </p>

      <p className="paper-todo">
        Table 1 compares prior approaches to judging and recording contribution.
      </p>
      <Figure table caption={<>Prior approaches against features of evaluation, of the record and of decision and improvement. {has} has the feature, {part} a partial form of it, or a family where only some members have it, blank absent. Marks record what each approach provides by design, not what has been shown to work. Columns not self-explanatory are defined below.</>}>
        <MarkTable
          rowHead="Approach"
          groups={[
            { title: 'Evaluation', columns: [
              { head: <>Attributed<br />to the agent</> },
              { head: <>Net of tools<br />and materials</> },
              { head: <>Forecast from<br />descriptors</> },
              { head: <>Several metrics,<br />explicit priorities</> },
            ] },
            { title: 'Record', columns: [
              { head: <>Per step and<br />execution</> },
              { head: <>Pooled across<br />organisations</> },
              { head: <>Portable or<br />co-owned</> },
              { head: <>Not<br />self-reported</> },
            ] },
            { title: 'Decision and improvement', columns: [
              { head: <>Parties<br />decide</> },
              { head: <>Eligibility<br />by criteria</> },
              { head: <>Work<br />self-selected</> },
              { head: <>Improvement<br />credited</> },
            ] },
          ]}
          rows={[
            { name: 'Supervisor appraisal and relational contracts', marks: 'p..p...p...p' },
            { name: 'Peer and cooperative assessment', marks: 'p......h..pp' },
            { name: 'Value-added models', marks: 'hphppp.hpp..' },
            { name: 'Worker and firm effects', marks: 'hpp..h.h....' },
            { name: 'Piece rates', marks: 'h.p.h..h....' },
            { name: 'Work measurement and standard rates', marks: '..h.hp.h....' },
            { name: 'REA and ERP records', marks: 'p...h..p....' },
            { name: 'Data cooperatives and trusts', marks: '.....hh.h...' },
            { name: 'Credit and employment reporting', marks: 'h.ppphphhp..' },
            { name: 'Professional licensing, certification and verifiable credentials', marks: 'h...phhhhhp.' },
            { name: 'Algorithmic management', marks: 'h.pph..h.pp.' },
            { name: 'Platform ratings and reputation', marks: 'h...h..phpp.' },
            { name: 'Open-source contribution records', marks: 'h...phhhhphp' },
            { name: 'Patents, citation and suggestion schemes', marks: 'h....hpph.hh' },
            { name: <strong>TBP</strong>, marks: 'hhhhhhphhhhh' },
          ]}
        />
      </Figure>
      <p className="paper-todo">
        Columns of Table 1 that need a definition. <em>Net of tools and materials</em>: an agent&rsquo;s effect is
        estimated apart from those of the tools, materials and other resources involved. <em>Forecast from
        descriptors</em>: the expected outcome is conditioned on the features of each instance of the work.{' '}
        <em>Per step and execution</em>: recorded at each step, each time it is done. <em>Portable or
        co-owned</em>: the agent can carry the record or shares in its ownership. <em>Parties
        decide</em>: those who use the record choose for themselves, rather than a manager choosing for them.{' '}
        <em>Eligibility by criteria</em>: who may take work is set by stated criteria on their record.{' '}
        <em>Improvement credited</em>: an agent who improves the method is credited when others gain from it.
        Licensing and verifiable credentials, patents, citation and suggestion schemes, and data cooperatives are rows
        without prose yet, and employment verification joins credit reporting.
      </p>
    </>
  );
}
