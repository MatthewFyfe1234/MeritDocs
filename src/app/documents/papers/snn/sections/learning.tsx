import { Figure } from '@/components/paper';
import { StepForecastFigure } from '../figures';

/** A subsection of the model, rendered within TheModel. */
export function Learning() {
  return (
    <>
      <h3>Learning from records</h3>
      <p>
        As projects accumulate, their records teach in several directions. Each ties its metrics to its context, so a
        result can be traced to its source. The forecast is corrected (Figure 5),
        agents see where they could improve, and the effects of tools, conditions and earlier steps are told apart. Risk is learned as well as rates, since the spread of the records shows how far the work may overrun,
        which a price must allow for.{' '}
        <span className="paper-todo">Rare outcomes are learned too. An accident is too rare in one firm&rsquo;s
        records to say much about its causes, but a trace shared across firms gathers enough to show where harm
        follows a step, a tool or a condition.</span>
      </p>
      <Figure caption="The forecasts of Figure 2 once there are records (points), with the heuristics dashed. Time rises faster than its heuristic, as the area to cover grows faster than the diameter. Waste does not depend on the diameter, being what is left in the bowl. The records also tell two confectioners apart: A is quicker and B wastes less, so which is preferred depends on the priorities. The scatter of the points about each line is the risk. Numbers are illustrative.">
        <StepForecastFigure learnt />
      </Figure>
      <p>
        In the kitchen, a worn palette knife shows across everyone who uses it, icing is seen to slow in the afternoon
        once the ovens have warmed the room, and a sponge that domes is traced back to the baker. Further context is
        unseen in the confectioners&rsquo; own records, such as who executed the steps before theirs. If B always
        follows a baker whose sponges dome, the forecast for the pair reflects it, whether or not anyone knows the
        cause.
      </p>
      <p>
        Each step therefore learns from its own records,
        since the properties of what it receives are among them, and no error need be passed back through the network.{' '}
        <span className="paper-todo">Nor need it wait for the project to finish, as each step teaches as soon as it
        ends.</span>
      </p>
      <p>
        As the records tell the options apart, whether processes, agents, tools or materials, the priorities can weigh
        one against another. Whatever is chosen then adds records of its own.
      </p>
    </>
  );
}
