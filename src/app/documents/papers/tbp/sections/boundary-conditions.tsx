import { Cite } from '@/components/paper';

export function BoundaryConditions() {
  return (
    <>
      <h2>Boundary conditions</h2>
      <p className="paper-todo">
        The boundary conditions fall into three groups, the model&rsquo;s limitations, incentives, and governance and law.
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
      <ToReview />
    </>
  );
}

/** The rest of the section, grey until reviewed; paragraphs move up into BoundaryConditions as they are done. */
function ToReview() {
  return (
    <div className="paper-todo">
      <h3>Incentives</h3>
      <p>
        <strong>The ratchet effect.</strong> Because the trace shows what is achievable, workers may withhold output
        to avoid rates being cut <Cite id={['gibbons1987', 'roy1952', 'bouwens2011']} />. A change to the process is credited to whoever made it, across
        the executions of those who adopt it (Section 4.8), so improving a step does not lower the innovator&rsquo;s
        return. Workers who
        did not innovate are then evaluated against the tightened forecast, and their standing falls until they adopt
        the practice, for which training is the route. Difficulty is carried by descriptors and conditioned on, so
        harder work is evaluated against a correspondingly harder forecast. The forecast is also drawn from
        peers&rsquo; executions, so informal help that improves a colleague&rsquo;s execution tightens it slightly against
        the helper, a weaker form of the relative evaluation that discourages cooperation <Cite id="lazear1989" />. In a
        large commons one colleague moves the pooled forecast little, and help given within joint work can appear as a
        co-worker effect <Cite id="jaravel2018" />, but help outside recorded work is not credited, and collective
        withholding of the kind Roy documents is a group response that individual credit does not address.
      </p>
      <p>
        <strong>Crediting innovation.</strong> Priority by first recording invites the registration of speculative
        variants, but a variant is credited only with measured gain, so one that changes nothing earns nothing.
        Variants used together share a gain that cannot always be split. A variant built on an earlier one raises the
        question of how its gain is shared along the chain, as with cumulative innovation under
        patents <Cite id="scotchmer1991" />, and the trace records the order in which variants were recorded, not
        whether one was built on another.
      </p>
      <p>
        <strong>Crowding out.</strong> Measuring contribution and rewarding it can displace the intrinsic motivation
        behind it <Cite id={['deci1999', 'benabou2003']} />. A trace the worker co-owns, informing
        decisions rather than making them, is less likely to be experienced as control, but the risk remains where
        reward follows the record closely.
      </p>
      <p>
        <strong>Compelled disclosure.</strong> The unravelling that draws organisations into the commons applies to
        workers too. A worker who withholds their record may be presumed to be hiding a poor one, so co-ownership can
        become disclosure under pressure. Unravelling assumes quality that is verifiable and comparable on one scale,
        so with a record that is multidimensional and estimated with noise it is likely to be partial.
      </p>

      <h3>Governance and law</h3>
      <p>
        <strong>Starting the commons.</strong> The value of the commons grows with participation, so it is low at
        the outset. The interests of parties in hosting it, and the reward for improving it, partly address this.
      </p>
      <p>
        <strong>Definition of outputs and metrics.</strong> The commons fixes what each step outputs and how it is
        measured. A party able to define these could favour its own tools or methods. Where the process is open and
        can be forked, competing variants check this. Forking also fragments the commons, whose value depends on its
        scale. The parties who gain most from the commons, such as toolmakers, are also best placed to bend its
        definitions toward their own products.
      </p>
      <p>
        <strong>Competition law.</strong> Pooling detailed time, cost and material data across competing organisations
        is an exchange of information between competitors, which competition law in the EU, the UK and the United
        States restricts where it facilitates collusion. Sharing workers&rsquo; performance and pay between employers is
        under particular scrutiny, and the United States has withdrawn its earlier safe harbour for such
        exchanges <Cite id="doj2023" />, while the EU&rsquo;s guidelines treat aggregated, historical benchmarking more
        leniently <Cite id="ec2023horizontal" />. A commons spanning an industry would need to aggregate or delay what
        competitors see of one another, which may limit its scale.
      </p>
      <p>
        <strong>Inference beyond performance.</strong> Records can reveal more than performance. Patterns of hours
        and absence may indicate health, pregnancy or union activity. Access to records must be limited to what
        attribution requires.
      </p>
      <p>
        <strong>Equality.</strong> Evaluation against a forecast ranks slower workers lower, including disabled
        workers and those whose hours are shaped by caring responsibilities. Conditioning on descriptors can appear
        neutral while producing disparate impact. Comparing records by context makes such differences visible. An agreed accommodation can
        enter as an attribute of the agent, so that the comparison conditions on it and works for the worker as well
        as against them, at the cost to privacy noted above. What is done about remaining differences is a matter
        for the parties and for law.
      </p>
      <p>
        <strong>Allocation.</strong> Allocating a share of work, as a check on choice, removes the choice for that
        share. In some domains, such as healthcare, allocation raises questions of consent and of fairness to those
        allocated, which the parties and the law must settle.
      </p>
      <p>
        <strong>Automating decisions.</strong> TBP remains distinct from algorithmic management only while decisions
        other than eligibility
        remain with the parties. An implementation that automates selection or pay reconstitutes the central controller
        the model avoids.
      </p>
      <p>
        <strong>Residual transaction costs.</strong> TBP does not remove the cost of coordination. The trace must be
        verified, the commons governed and its definitions maintained. It replaces repeated, boundary-specific efforts
        with shared infrastructure.
      </p>
    </div>
  );
}
