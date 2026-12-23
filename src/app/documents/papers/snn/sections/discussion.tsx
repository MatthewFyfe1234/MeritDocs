import { Cite } from '@/components/paper';

export function Discussion() {
  return (
    <>
      <h2>Discussion and limitations</h2>
      <h3>Implications</h3>
      <p className="paper-todo">
        <strong>The reversal of roles.</strong> Most AI is set to do the work in people&rsquo;s place. Here people do
        the work and improve the process, and the network coordinates them, valuing, routing and composing their work,
        and shows who contributed what. Its intelligence sits where management does, between client and work, rather
        than where the worker does.
      </p>
      <p className="paper-todo">
        <strong>Retention.</strong> No unit is pruned, so what the network has learned is kept when it falls out of
        use. Production loses such knowledge when the people and firms who held it move on, and rebuilds it at cost
        when the conditions that called for it return, as with a supply that resumes, a season, a material revived or
        a regulation reversed. In the network the units and their records remain, and a returning condition is
        forecast from what was learned before. Optimising for present conditions therefore does not narrow what the
        network can deliver, much as the immune system keeps a broad repertoire while it responds to present
        threats. A unit brought back forecasts from older records, and with recent records weighted more heavily its
        spread is wider, so the forecast carries the uncertainty its age implies.
      </p>
      <p className="paper-todo">
        <strong>Routines that outlive firms.</strong> In evolutionary economics routines are what markets select, but
        markets select whole firms, so a good routine is lost with a bad firm{' '}
        <Cite id={['nelson1982', 'nelson2002']} />. In the
        network routines are recorded and selected step by step, so a routine that performs well outlasts the firm
        that held it.
      </p>
      <h3>Implementation</h3>
      <p className="paper-todo">Fits at each step, from regression to conventional neural networks.</p>
      <p className="paper-todo">
        Records need not be kept whole. A fit can be updated from summaries of past records, such as their
        sufficient statistics, and older records summarised with age, which the model leaves to implementation.
      </p>
      <p>
        Priorities will typically be set in layers. A regulator sets a baseline, an organisation may set its own above
        it, and the client&rsquo;s priorities then apply within the range that remains. The limits set at each layer may
        or may not be visible to the client.
      </p>
      <h3>Limitations</h3>
      <p className="paper-todo">Stated plainly.</p>
      <p className="paper-todo">
        <strong>Identifying effects.</strong> An agent&rsquo;s, tool&rsquo;s or material&rsquo;s effect can be told
        apart only where the records connect it to others, through work done in common, and where the choice of work
        does not follow difficulty the descriptors miss. Agents select their own work, so one who takes work easier
        than its descriptors say appears better than it is. The conditions, and the means of meeting them, are set out
        in TBP <Cite id="fyfe2027tbp" />.
      </p>
      <p className="paper-todo">
        <strong>Coordination.</strong> The network forecasts each step and the whole, and returns the process and the
        agents, but does not schedule. When each step runs, and how an agent&rsquo;s commitments across projects are
        reconciled, are left to scheduling, which can take the network&rsquo;s forecasts as its durations.
      </p>
      <p className="paper-todo">
        Keeping every unit costs storage and enlarges the space of options to be searched at each query.
      </p>
    </>
  );
}
