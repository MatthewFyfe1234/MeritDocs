import { Proposition } from '@/components/paper';

export function Propositions() {
  return (
    <>
      <h2>Propositions</h2>
      <p className="paper-todo">
        Order: stigmergy, pay and verification cost rest only on the model, and each contributes to performance.
        Performance, growing with the number of parties and helped by the cheapening of claims, draws the commons to
        scale. At scale across organisations, ownership of the trace is shared, and with attribution, proportionate
        pay and pooled records, the limit on cooperative scale eases. Open the section by stating this structure.
      </p>
      <p className="paper-todo">
        Proposition (stigmergy): stigmergic coordination emerges from the model. Agents read the trace and self-select
        their work, their executions add to the trace, and the trace guides subsequent eligibility; reduced management overhead follows. Disconfirmed by: selection that does not respond to the
        trace, or coordination that still depends on instruction.
      </p>
      <p className="paper-todo">
        Proposition (pay): pay proportionate to attributed performance draws workers who expect to perform well and
        improves the performance of existing workers, as they know their pay follows their outcomes. Disconfirmed by:
        no gain in performance where pay moves to attributed records. Argue from lazear2000 (sorting and incentive
        effects) and shearer2004.
      </p>
      <p className="paper-todo">
        Proposition (verification cost): where parties verify one another bilaterally, verification grows with the
        number of verifying pairs times the number of factors, up to p²f where all p parties deal with one another;
        recorded once against a common process and read by all, it grows with pf. State with a short derivation, net
        of the cost of governing the commons, and assuming trusted capture. Disconfirmed by: verification effort
        that does not fall as parties move from bilateral checks to the shared record. Argue from the verification
        paragraph in Implications (pagano1993 for the same move in credit reporting).
      </p>
      <p className="paper-todo">
        Proposition (performance): parties working through a commons deliver better value than those outside it,
        through reduced overhead, better forecasts and selection, and credited innovation. Disconfirmed by: no
        difference in delivered value between parties inside and outside a commons.
      </p>
      <p className="paper-todo">
        Scale: argue from three forces. The network effect and unravelling (moved from Related work), and the
        cheapening of claims: as generative AI lowers the cost of claims but not of instrumented records, claims
        carry less information and records gain value relative to them, hastening selection on the trace (the
        Motivation's generative AI paragraph; spence1973, simon1971, galdin2025). Add to the disconfirmation: no
        shift toward selection on records as claims cheapen.
      </p>
      <Proposition name="Scale">
        <p>
          Within an operational domain, the network effect draws a process commons toward the domain&rsquo;s full
          scale, subject to the aggregation competition law requires (Sections 3 and 6). It would be disconfirmed by commons that remain fragmented among parties executing the
          same steps, where parties can join on the same terms.
        </p>
      </Proposition>
      <Proposition name="Ownership">
        <p>
          As a process commons spans organisations, employers converge on pooling records, and the dependence of data
          quality on worker cooperation extends this to shared ownership of the trace with the worker (Section 3). It would be disconfirmed by commons spanning organisations in which
          employers retain exclusive control of records.
        </p>
      </Proposition>
      <p className="paper-todo">
        Proposition (cooperative scale): attribution against a shared process eases the limit on the scale of
        cooperative organisation. It replaces mutual observation, so the cost of assessing contribution does not rise
        with membership, proportionate reward keeps higher-ability members without giving up cooperative ownership,
        and pooled records let a small cooperative forecast and compare without first growing. Collective
        decision-making remains (hansmann1996). Disconfirmed by: cooperatives in a commons losing higher-ability
        members, or meeting the same ceiling on size, as those outside it. Argue from the cooperatives paragraph in
        Implications.
      </p>
    </>
  );
}
