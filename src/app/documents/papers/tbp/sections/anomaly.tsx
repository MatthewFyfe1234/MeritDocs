import { Cite } from '@/components/paper';

export function Anomaly() {
  return (
    <>
      <h2>Motivation</h2>
      <p>
        The focus of this paper is the human parties to production, those involved in it and those subject to it:
        the client, the worker and the public. Serving them requires solutions that also serve the interests of the
        organisation, through which most production is arranged. The section also considers emerging trends, generative AI
        among them, as likely to sharpen the challenges each faces.
      </p>
      <p>
        <strong>The client.</strong> Much of what clients value in what they buy is its provenance, in the broad
        sense of how, from what and by whom it was made, including its carbon, safety and labour. These are largely
        credence qualities, which cannot readily be verified even after purchase <Cite id={['darby1973', 'dulleck2006']} />. Clients
        compare suppliers on perception rather than on comparable records of measured performance, and measures published to help them are
        gamed <Cite id="dranove2003" />. Claimed reductions in carbon emissions can be
        overstated <Cite id="delmas2011" />, since emissions arising across a supply chain cannot reliably be
        attributed to the organisations or steps that cause them <Cite id="klaassen2021" />. Before delivery, clients also need a forecast of a supplier&rsquo;s time,
        cost and reliability, qualities observable only after delivery <Cite id="nelson1970" />, and such forecasts
        are systematically optimistic, in large projects especially <Cite id={['flyvbjerg2002', 'buehler1994']} />.
        Clients fall back on suppliers they know, but relational contracts depend on repeated interaction and do not
        extend far beyond it <Cite id={['levin2003', 'thompson2003']} />. Clients therefore pay for what they cannot
        check, and what they value often goes unmet.
      </p>
      <p>
        <strong>The organisation.</strong> Where quality cannot be demonstrated, buyers pay for the average, and
        suppliers of better quality are under-rewarded and may withdraw <Cite id="akerlof1970" />. An organisation
        that genuinely reduces its emissions likewise cannot demonstrate it. In the investor-owned firm, contribution is assessed by supervisors and,
        where they cannot observe it, by proxies. As interdependence between units rises, firms move from local to
        aggregate measures <Cite id="bushman1995" />, giving up individual attribution where it is most needed, and
        improvements stall where pay cannot credit those who bear their cost <Cite id="atkin2017" />. Coordination falls
        as work crosses organisational boundaries, according to a study of research collaborations, in which those
        spanning more universities coordinated less and achieved less <Cite id="cummings2007" />. In the
        cooperative, contribution is assessed by mutual observation. This works in small groups and fails as they
        grow. Monitoring costs and group size limit collective
        action <Cite id="olson1965" />, governance costs rise with the size and
        diversity of membership <Cite id="hansmann1996" />, their higher-ability members are the most likely to
        leave, since pay is compressed relative to contribution <Cite id="burdin2014" />, and self-managing organisations meet the same limits <Cite id="lee2017" />. Organisations therefore cannot win
        work on what they deliver, and competition is stifled.
      </p>
      <p>
        <strong>The worker.</strong> Pay in practice is only weakly related to
        performance <Cite id="bakerjensen1988" />. Supervisory judgement is open to
        favouritism <Cite id="prendergast1996" /> and shaped by the supervisor&rsquo;s own purposes <Cite id="murphy1995" />,
        and in performance ratings the idiosyncrasies of the rater account for more of the variance than the
        performance rated <Cite id="scullen2000" />.
        Take a salary review. The owner sees aggregate profit, the person deciding applies criteria the others cannot
        see, and the worker cannot tell which efforts count. Workers withhold
        knowledge that would benefit colleagues <Cite id="connelly2012" />, and relative evaluation discourages
        cooperation <Cite id="lazear1989" />. Those closest to the work, who see where it could be improved, have
        little means to direct improvement beyond their own team, or to be credited for it.
      </p>
      <p>
        <strong>The public.</strong> The public bears effects of production that fall outside the exchange, on those
        who neither bought nor made it, such as carbon, waste and risk to safety <Cite id={['pigou1920', 'coase1960']} />.
        The client has little reason to weigh them, and the public, which bears them, cannot attribute them to the
        steps and organisations that cause them. Regulation, which acts for the public, acts instead on claims,
        targets, averages and procedures. Rules on green claims govern what is said about
        performance <Cite id="delmas2011" />, targets such as net zero set an end state without an attributed path to
        it, emissions across supply chains are largely estimated from industry averages, so a supplier that reduces
        its own is credited with the average <Cite id="ghgprotocol2013" />, and certification and audit check that
        procedures exist more than what they deliver <Cite id="locke2013" />. Vehicles tested for emissions at a
        checkpoint rather than in use were engineered to pass the test <Cite id="thompson2014" />. Rules are rarely
        evaluated after the fact, so regulators see little of what a rule actually changed <Cite id="aldy2014" />.
        Where emissions are measured at source, as for large installations under emissions trading, regulation does
        act on attributed performance. Indicators published to close the gap are gamed, and the more they are used
        for decisions, the more they are corrupted <Cite id={['bevan2006', 'campbell1979']} />. Attribution would not
        by itself make clients weigh these effects, but it would let a price, a regulation or a rule of procurement
        act on them at the step that causes them.
      </p>
      <p>
        <strong>The parties together.</strong> Each party acts reasonably on what it can see, and the misalignment
        arises from how these local decisions interact, so it belongs to the system rather than to any one party. In
        a supply chain, each party ordering rationally on the orders it receives amplifies variation in demand
        upstream <Cite id="lee1997" />. Where deception pays, it persists as an equilibrium of the market without any
        one party intending it <Cite id="akerlof2015" />, and the structure of rewards decides whether effort goes
        into production or into capturing what others produce <Cite id="baumol1990" />. A remedy at a single
        boundary leaves unchanged what each party can see. Among the places to intervene in a system, the structure
        of its information flows has more leverage than its parameters: in otherwise identical houses, electricity
        use was about 30 per cent lower where the meter was in the front hall <Cite id="meadows1999" />.
      </p>
      <p>
        <strong>Generative AI.</strong> Where the agent is a generative AI system, the gap widens. Its contribution
        varies sharply by task. It improved performance on tasks within its capabilities while degrading it on tasks
        just beyond them, a boundary not apparent in advance <Cite id="dellacqua2023" />, and in field and
        experimental studies it raised the productivity of less skilled or less experienced workers
        most <Cite id={['brynjolfsson2025', 'noy2023']} />. Its contribution therefore has to be observed step by step.
        Its explanations of its own reasoning often do not reflect what produced its outputs <Cite id="turpin2023" />,
        and its outputs can be fluent but wrong <Cite id="ji2023" />, so its own account cannot serve as the record.
        Where people and AI work on a step together, it is unclear whose contribution produced the outcome. Generative
        AI also lowers the cost of producing claims at every boundary, such as applications, proposals and marketing,
        without lowering the cost of verifying them. A signal informs only while it is costly to
        send <Cite id="spence1973" />, so as claims become cheap they carry less information, and each boundary fills
        with them, consuming the attention of those who receive them <Cite id="simon1971" />. On a freelancing platform, employers paid a premium for applications
        tailored to the job until language models could write them, after which the premium disappeared and
        applications ceased to signal ability <Cite id="galdin2025" />. Where competitors gain equally, the gain is largely competed
        away <Cite id="porter1996" />, while the cost of screening falls on whoever receives the claims.
      </p>
      <p>
        <strong>The cost of bridging.</strong> Considerable economic activity is spent bridging these gaps.
        Wallis and North estimated that the transaction sector, the resources spent arranging and enforcing exchange
        rather than producing, grew from about a quarter of United States gross national product in 1870 to around 45 per
        cent by 1970 <Cite id="wallis1986" />, a share of which is spent bridging them. Within firms the estimate counts only the wages of occupations primarily engaged in such work (managers, clerks, foremen and the like), and so omits the coordination carried out by those classed as production workers. Jayadev and Bowles estimate that a substantial share of the
        workforce is employed as guard labour, including supervisors as well as security and
        enforcement <Cite id="bowles2006" />. Guarantees, brands and licensing arise to counteract uncertainty about
        quality <Cite id="akerlof1970" />, and much of the bridging work is of this kind. Between client and organisation
        this work is sales, procurement and tendering, between worker and organisation recruitment and appraisal,
        within organisations supervision, and at the regulatory boundary audit, inspection and certification.
        Insurance prices risk on broad categories because conduct cannot be
        observed <Cite id="rothschild1976" />, and credentials signal ability
        that employers cannot see directly <Cite id="spence1973" />. These costs continue when delivery fails.
        Disputes, claims and litigation over who caused a failure are costs incurred after the fact, which
        transaction-cost economics treats as part of the cost of exchange <Cite id="williamson1985" />, and each turns
        on evidence of what was delivered and by whom.
      </p>
      <p>
        In each case, what is delivered is evaluated subjectively rather than measured objectively, by clients on
        perception, by supervisors and proxies in investor-owned firms, by peers in cooperatives, by the public
        on published indicators, and, where the agent is an AI, on its own account. Each boundary is a measurement
        gap, and within organisations and cooperatives the gap widens as production grows in scale and complexity.
        Capture is increasingly instrumented, through telemetry in tools, machinery such as combines that record as
        they work, and workforce and inventory systems, so the records that would close these gaps are increasingly
        available, as on-board computers made delivery in trucking verifiable <Cite id="bakerhubbard2004" />.
      </p>
    </>
  );
}
