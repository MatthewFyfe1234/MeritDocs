import { Cite, Proposition } from '@/components/paper';

export function Propositions() {
  return (
    <>
      <h2>Propositions</h2>
      <p>
        Each proposition is stated so as to be falsifiable, with the observation that would disconfirm it. The first
        four follow from the model, and the rest concern its wider effects, on the commons, on organisations and
        on the public.
      </p>

      <p>
        In the model, the functions of the manager&rsquo;s role pass elsewhere: stating needs and priorities to the
        client, allocating work to the agents who self-select it, monitoring it to the trace, judging who is fit for it
        to the agent&rsquo;s record of experience and performance, and training to experienced agents.
      </p>
      <Proposition name="Reduced overhead">
        <p>
          Coordinating work through the trace costs less than managing it, within a single organisation as well as
          across several.
        </p>
        <p>
          <strong>Disconfirmed if</strong> the functions passed elsewhere, with the keeping of the trace, cost as much
          as the management they replace.
        </p>
      </Proposition>

      <p>
        Attribution enables an agent&rsquo;s contribution, on each metric, to be isolated from its context accurately
        enough that compensation can be fairly established.
      </p>
      <Proposition name="Aligned incentives">
        <p>
          Pay in proportion to attributed contribution attracts more productive workers and improves the performance of
          existing ones, as paying for output has been shown to do <Cite id={['lazear2000', 'shearer2004']} />.
        </p>
        <p>
          <strong>Disconfirmed if</strong> performance does not improve where pay moves to attributed records.
        </p>
      </Proposition>

        <p>
          Attribution enables the gain from an innovation to be isolated across all who adopt it, and credited to the
          innovator. One kept private improves only the innovator&rsquo;s own work.
        </p>
        <Proposition name="Innovation diffusion">
          <p>
            Crediting innovators when others adopt their innovations makes sharing pay better than keeping an
            innovation private, so innovations diffuse faster.
          </p>
          <p>
            <strong>Disconfirmed if</strong> innovations diffuse no faster where innovators are credited than where
            they are not.
          </p>
        </Proposition>

      <p>
        Claims inform only while they are costly to make <Cite id="spence1973" />, and are checked again at every
        boundary. Work recorded once can be read by all parties, as lenders rely on credit
        bureaus <Cite id="jappelli2000" />.
      </p>
      <Proposition name="Demonstrable value">
        <p>
          Reading a shared record costs less than making and evaluating claims, and is a more reliable guide to value.
        </p>
        <p>
          <strong>Disconfirmed if</strong> choices made on the record cost as much as those made on claims, or turn out
          no better.
        </p>
      </Proposition>

      <p>
        The gains above draw parties to the commons, and the records of each that joins improve the forecasts of the
        rest. Employers would each rather withhold their own records <Cite id="greenwald1986" />, but they gain from
        each other&rsquo;s when hiring, and where clients select on the trace, absence from it is taken as a sign of
        poor quality <Cite id={['grossman1981', 'milgrom1981']} />.
      </p>
      <Proposition name="Growing commons">
        <p>
          A process commons tends to spread among those whose existing work its process describes, as employers give up
          exclusive control of their records in return for access to the pooled trace.
        </p>
        <p>
          <strong>Disconfirmed if</strong> employers doing the same work stay out of commons they could join on the
          same terms, rather than share control of their records.
        </p>
      </Proposition>

      <p>
        An organisation may add mechanisms to rank, hide or allocate work, moving the system towards algorithmic
        management, but they add cost and break down trust.
      </p>
      <Proposition name="Prevailing stigmergy">
        <p>
          Among organisations that adopt TBP, those whose agents self-select their work from the trace tend
          to do better than those that add mechanisms to steer them.
        </p>
        <p>
          <strong>Disconfirmed if</strong> organisations that add such mechanisms keep their workers and clients as
          well as those that do not.
        </p>
      </Proposition>

      <p>
        As organisations grow, individual contribution becomes harder to observe <Cite id="olson1965" />. Attribution
        keeps it visible at any size.
      </p>
      <Proposition name="Aligned scale">
        <p>
          Alignment falls less as an organisation grows where contribution is attributed, whatever its structure.
        </p>
        <p>
          <strong>Disconfirmed if</strong> alignment falls with size as much where contribution is attributed as where
          it is not.
        </p>
      </Proposition>

      <p>
        Costs that fall on the public, such as carbon and waste, are regulated by the state, which cannot observe or
        control them at the step that causes them. Shared resources are sustained where users monitor them and set
        their own rules <Cite id="ostrom1990" />, and the trace lets them do so.
      </p>
      <Proposition name="Agreed bounds">
        <p>
          Where costs borne by the public are attributed and visible, the parties to a commons tend to agree bounds on
          them.
        </p>
        <p>
          <strong>Disconfirmed if</strong> bounds are agreed no more often where such costs are attributed than where
          they are not.
        </p>
      </Proposition>
    </>
  );
}
