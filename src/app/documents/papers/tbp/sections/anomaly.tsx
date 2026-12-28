import { Cite } from '@/components/paper';

export function Anomaly() {
  return (
    <>
      <h2>Motivation</h2>
      <p>
        The focus of this paper is the human parties to production, those involved in it and those subject to it:
        the client, the worker and the public. Serving them requires solutions that also serve the interests of the
        organisation, through which most production is arranged. The section sets out the challenges each party faces,
        and then the boundaries between them, where those challenges arise.
      </p>
      <h3>The parties</h3>
      <p>
        <strong>The client.</strong> Much of what clients value in what they buy is its provenance: how, from what and
        by whom it was made, including its carbon, safety and labour. Claims about carbon, origin and quality are
        often misleading or unsubstantiated <Cite id="ec2020claims" />, and forecasts of time and cost are routinely
        optimistic <Cite id="flyvbjerg2002" />. Little of what clients value can be checked, even after
        purchase <Cite id="darby1973" />, so they choose on reputation, price and habit rather than on what suppliers
        have delivered, and accept that what they value often goes unmet.
      </p>
      <p>
        <strong>The organisation.</strong> An organisation cannot reliably tell what its workers, tools and materials
        each contribute <Cite id="alchian1972" />, so it allocates, rewards and improves work on judgement and
        aggregate measures, and the larger it grows the less it can see <Cite id="bushman1995" />. Nor can it show clients or prospective workers what it delivers, so one
        that delivers better, or genuinely cuts its emissions, is paid much the same as the
        rest <Cite id="akerlof1970" />. Organisations therefore reward the people and resources they use on judgement
        rather than on what each contributes, and compete on claims and reputation rather than on what they deliver.
      </p>
      <p>
        <strong>The worker.</strong> Workers have no clear way to demonstrate their capability, to their employer or
        a prospective one <Cite id="greenwald1986" />, or to see clearly where it falls short and who does the work
        better, since what each contributes is seen through claims or a supervisor&rsquo;s judgement rather than
        recorded evidence. Their pay is only weakly related to what they contribute <Cite id="bakerjensen1988" /> and
        rests on that judgement, in which the rater accounts for more of a rating than the performance
        rated <Cite id="scullen2000" />. They therefore advance on credentials <Cite id="spence1973" /> and
        relationships rather than on what they deliver. <span className="paper-todo">Where reward falls out of line
        with contribution, effort falls with it <Cite id={['adams1965', 'akerlof1990']} />, and high effort met with
        little reward predicts strain and ill health <Cite id="siegrist1996" />.</span>
      </p>
      <p>
        <strong>The public.</strong> Regulators, acting on behalf of the public, cannot reliably measure the effects of
        production that fall on it, such as carbon, waste and risk to safety <Cite id="pigou1920" />, at the
        organisations and steps that cause them, so they act instead on claims, averages and procedures. Emissions
        across supply chains are largely estimated from industry averages, so a supplier that reduces its own is
        credited with the average <Cite id="ghgprotocol2013" />, and audits check that procedures exist more than what
        they deliver <Cite id="locke2013" />. Where performance is checked only at a test, what is tested is
        engineered to pass it, as vehicles were for emissions <Cite id="thompson2014" />.
      </p>
      <h3>The boundaries</h3>
      <p>
        As production specialises, it is divided among more parties, and the gains from specialisation are limited by
        the cost of coordinating them <Cite id="becker1992" />. Each party acts in its own interest, and the loss from
        their divergent interests arises where one cannot see what the other does <Cite id="holmstrom1979" />. The
        boundary between two parties is where one cannot see what the other does, so the more production is divided,
        the more of what each party delivers goes unseen by the others.
      </p>
      <p>
        <strong>Sustainability.</strong> The environmental impact of producing the same product can vary 50-fold
        between producers, and across food products a quarter of producers account for over half of each
        product&rsquo;s impact <Cite id="poore2018" />. Impacts across supply chains are reported as
        averages <Cite id="ghgprotocol2013" />, so the variation goes unseen. Without visibility between parties, the
        lower-impact producer goes unrecognised: clients cannot choose it, regulators cannot reward it, and other
        producers cannot learn from it.
      </p>
      <p>
        <strong>Generative AI.</strong> Generative AI lowers the cost of producing claims between parties, such as applications,
        proposals and marketing, without lowering the cost of checking them. A signal informs only while it is costly to
        send <Cite id="spence1973" />, so as claims become cheap they carry less information, as applications on a
        freelancing platform did once language models could write them <Cite id="galdin2025" />. AI also does part of the work itself, and there its
        contribution varies sharply by task <Cite id="dellacqua2023" /> and its own account of what it did is
        unreliable <Cite id="turpin2023" />, so the work becomes harder to see as well as the claims.
      </p>
      <p>
        <strong>The cost of bridging.</strong> Much of the cost of production goes on bridging the boundaries rather
        than on the work. Between client and organisation it is spent on marketing, sales, procurement and tendering,
        and on the brokers, agencies and platforms that charge for standing between them. Between worker and
        organisation it goes on recruitment, credentials, appraisal, supervision and management, and between
        organisation and public on regulation, audit, inspection and certification. Insurance, across all of them,
        prices risk on broad categories because conduct cannot be observed <Cite id="rothschild1976" />. When delivery fails, the cost continues in
        disputes and litigation, each turning on evidence of what was delivered and by
        whom <Cite id="williamson1985" />. Together these make up most of a unit of cost before the work itself
        (Figure 1).
      </p>
    </>
  );
}
