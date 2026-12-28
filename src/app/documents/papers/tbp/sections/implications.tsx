import { Cite, Figure } from '@/components/paper';

/** Table 3: the party read, what its record shows, what that rewards and who gains. */
const GAINS = [
  ['Client', 'payment, changes and delays', 'pay on time and specify clearly', 'the worker and the organisation'],
  ['Organisation', 'delivery, and how it pays and supports its workers', 'deliver what it promises and treat workers well', 'the client and the worker'],
  ['Worker', 'contribution, net of tools and conditions', 'work well, teach and share improvements', 'the client, other workers and the organisation'],
  ['Toolmaker, material supplier', 'performance in use', 'make better and safer tools and materials', 'the client, the worker and the organisation'],
  ['Educator', 'how those they trained go on to perform', 'teach what works', 'the worker and the organisation'],
  ['All of them', 'carbon, waste and harm, at the step that causes them', 'reduce them, where a client or a bound gives them weight', 'the public'],
];

export function Implications() {
  return (
    <>
      <h2>Implications</h2>
      <h3>For the parties</h3>
      <div>
        <p>
          Each party is read by the others, so each gains twice: it chooses on the records of others, and those others
          have reason to improve because they are read (Table 3).
        </p>
        <Figure table caption={<>What is read of each party, and who gains from it.</>}>
          <table>
            <thead>
              <tr>{['Party read', 'The record shows', 'So it pays them to', 'Who gains'].map((h) => <th key={h} style={{ textAlign: 'left' }}>{h}</th>)}</tr>
            </thead>
            <tbody>
              {GAINS.map((row) => (
                <tr key={row[0]}>
                  {row.map((cell, i) => <td key={i} style={{ textAlign: 'left', verticalAlign: 'top' }}>{cell}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </Figure>
      </div>

      <p>
        <strong>The client</strong> chooses a supplier on attributed records rather than on claims, so it can
        compare suppliers it has never used, with a forecast on whichever recorded metrics it values, such as time,
        cost or carbon. What is recorded of how, from what and by whom a product was made can be read from the trace.
        The client&rsquo;s own record works in its favour too, since one that shows, for example, prompt payment can
        expect better prices and its choice of suppliers.
      </p>
      <p>
        <strong>The organisation</strong> can demonstrate what it delivers and win work on it. It can choose its
        workers, tools and clients on their records, weighing what each brings against how predictable it is, as a fast
        worker may be erratic and a regular client slow to pay.
      </p>
      <p>
        The usual dynamics of age and scale change significantly. A new organisation normally lacks experience and a
        reputation, while an established one tends to grow rigid and lose the alignment it began with. With a pooled
        trace, the new one can forecast from the experience of others and build a reputation quickly, and the
        established one can maintain alignment as it grows, without its management growing with it, since agents
        coordinate through the trace. Scaling challenges within the cooperative model can also be better met, since attribution does not weaken with
        size as mutual observation does, and proportionate reward can keep the higher-ability members who tend to
        leave <Cite id="burdin2014" />. A standard model also leaves fewer
        decisions to make collectively, as work is self-selected and pay can follow the record, which lowers the cost
        that Hansmann <Cite id="hansmann1996" /> treats as the binding constraint. What remains is
        largely how much to invest, since where to invest, in which capabilities, tools and materials, is evidenced by
        the trace.
      </p>
      <p>
        <strong>The worker</strong> can take their record with them, so their value to a new employer is established
        from the outset, rather than negotiated over years or held hostage by the last. They can
        also choose an organisation on its record, as it chooses them on theirs. Decisions on reward
        are made against criteria they can see, which reduces the arbitrary power
        Anderson <Cite id="anderson2017" /> describes as &lsquo;private government&rsquo;.
      </p>

      <p>
        <strong>The public</strong> can express its priorities, such as carbon, waste and safety, to the regulator, and see in
        the trace whether they have been enacted.
      </p>
      <p>
        <strong>Regulators and insurers</strong> can act on harm and risk at the step that causes them, so a producer
        answers for its own record rather than for an average. Regulators can limit or price an outcome there, rather
        than prescribe a procedure, leaving the method to those who do the work. Best practice can then come from
        the workers whose methods prove best in the trace. Regulators can also read the effect of a
        rule in the records by jurisdiction or by date, and keep, change or withdraw it on what it did. Insurers can
        price risk on recorded conduct, by step, tool, site and worker, rather than on broad categories such as a trade
        or a workshop <Cite id="rothschild1976" />.
      </p>
      <p>
        <strong>Suppliers and educators</strong> are also informed by the trace. The records for each resource are
        read by whoever supplies it. Toolmakers and material manufacturers can read
        the performance of their products in use, as educators can read the executions of those they trained. Each can
        isolate the performance of what they offer, as shown for the worker (Section 4.5), and be
        credited for the innovations they deliver (Section 4.8).
      </p>

      <h3>For the boundaries</h3>
      <p>
        <strong>The tragedy of the commons</strong> arises where each party weighs only its own priorities, so costs
        that fall on others, such as carbon or waste, carry no weight in any choice. TBP provides a configurable set of
        mechanisms against it. Where the parties&rsquo; priorities are combined (Section 4.6), those who bear such a
        cost weigh it too, within the resolved priorities or as a bound that no party&rsquo;s priorities can trade away,
        so the many can keep the one in check. Both rest on the cost being traced to the step that causes it and the
        party that chose it, which supplies the monitoring on which governing a commons
        depends <Cite id="ostrom1990" />.
      </p>
      <p>
        <strong>Trust</strong> moves from the other party to the record. Where parties cannot see across a boundary,
        they rely on trust in one another, built through reputation and relationships. Where every party reads the
        same record, they can rely on the record instead, so parties who have never dealt with one another can deal
        on what it shows. The record must then itself be trusted, which reconciliation, records kept by more than
        one party and a ledger that no single party can alter <Cite id="catalini2020" /> support but do not
        guarantee.
      </p>
      <p className="paper-todo">
        <strong>Verification</strong> becomes cheaper and wider with the commons. Where parties verify one another
        directly, each pair checks every factor again, so the effort grows with the square of the number of parties.
        Recorded once against a common process, it grows only with their number, since every party reads the same
        record, as credit bureaus replaced checks between lenders with one shared record <Cite id="pagano1993" />.
        The saving is largest where parties deal densely with one another, and it is net of the cost of governing the
        commons. The commons also widens what can be verified. Control is allocated through ownership
        because what is delivered cannot be verified <Cite id={['grossman1986', 'hart1990']} />, so as more can be
        verified, ownership is needed less to settle it, as on-board computers changed asset ownership in
        trucking <Cite id="bakerhubbard2004" />.
      </p>
      <p className="paper-todo">
        <strong>The residual claim</strong>, the profit left once every other party is paid, goes to the owner.
        Alchian and Demsetz <Cite id="alchian1972" /> justify this by the owner&rsquo;s role as monitor: where no one
        can tell what each member of a team contributes, someone must monitor them, and holding the profit gives the
        monitor reason to do it well. Where each contribution is recorded and the record is held in common, monitoring
        no longer rests on one party&rsquo;s position, and this justification weakens. The output of a single joint
        execution still has no unique division where the work cannot be separated.
      </p>
      <p>
        <strong>The network effect</strong> adds value for every party, existing and new, with each party that joins,
        and across kinds of party: a worker who joins improves the forecasts clients read, and a client adds work for
        workers <Cite id="rochet2003" />. Forecasts improve with every execution and every product that shares a
        step <Cite id="bajari2019" />, and practices that perform better are seen by more parties and spread further.
      </p>
      <p>
        <strong>Hosting the commons</strong> may be done by any party with an interest in its records, such as a
        toolmaker, insurer, government, educator or union. An organisation may run one internally or lead one that
        others join, an industry association may run one for its members, or the process may be open-sourced. Where
        the commons is shared, so is the cost of maintaining the process, which a levy on those who read the pooled
        trace can fund.
      </p>

      <h3>For production</h3>
      <p>
        <strong>Pay</strong> can be proportionate to contribution rather than to the hours that stood in for it,
        because contribution is attributed to the agent who delivered it. Under piece rates (which TBP makes
        available without requiring) the record prices each execution. Under time rates it sets the rate, through
        grading, progression or bonus. The record also allocates risk between the parties. Work whose forecast is
        narrow can be taken at a fixed price, the agent keeping the gain from executing faster, while work whose
        forecast is wide can stay on time rates, the risk held by the organisation. Through these mechanisms, workers can also be incentivised to provide
        good records.
      </p>
      <p>
        <strong>A market for steps</strong> follows from self-selection, whatever the method of employment: the pay
        for each step rises or falls with the eligible agents willing to take it, so that no work goes
        unclaimed <Cite id="rosen1986" />. Its rate then reflects the supply of capability as well as the effort its forecast implies.
        Where eligibility is scarce, the higher rate raises the reward for innovation at that step, training included,
        so improvement is drawn toward it. Its prices carry what the trace
        has not recorded, as prices carry knowledge dispersed among those who trade <Cite id="hayek1945" />, so the
        two complement each other.
      </p>
      <p className="paper-todo">
        <strong>Jobs can form around strengths</strong>, since a record by step shows a worker&rsquo;s strengths and
        weaknesses rather than a single rank, so even a weaker worker learns which kinds of step they do best and can
        move toward work with more of them. Where those good at one kind of step, such as visualisation, prove clearly
        separable from those good at others, such as communication or computation, regrouping the steps into jobs that
        match is an innovation, credited like any other.
      </p>
      <p className="paper-todo">
        <strong>Routines that outlive firms</strong> follow from selecting them step by step. In evolutionary
        economics routines are what markets select, but markets select whole firms, so a good routine is lost with a
        bad firm <Cite id={['nelson1982', 'nelson2002']} />. With the commons, a routine that performs well outlasts
        the firm that held it.
      </p>

      <div className="paper-todo">
      <p>
        <strong>Gaming becomes harder</strong>, since it needs one of the two gaps set out in Section 4.6. A record
        departs from what was delivered where it is false, but an execution is recorded by more than one party, such
        as the agent who delivers an output and whoever receives it, and reconciliation catches records that do not
        balance. The allocated share shows whether agents choose work easier than its descriptors say, as providers
        turned away sicker patients once report cards on their outcomes were published <Cite id="dranove2003" />.
        What a party values but the commons does not record stays open to gaming until it is added as a metric, and a
        party that keeps returning to an option for reasons the records do not explain shows that something it values
        is missing. Gaming remains possible where only one party observes what is recorded, where all who observe it
        gain from it, as with the vehicles engineered to pass their emissions test (Section 2), and where both sides
        misreport the descriptors alike. Withholding output to avoid a tighter forecast is taken up in Section 7.
      </p>
      </div>
    </>
  );
}
