import { Cite, M, Rev } from '@/components/paper';

export function Evaluation() {
  return (
    <>
      <h2>Evaluation</h2>
      <Rev block>
        <h3>Verification</h3>
        <p>
          <strong>The mechanisms behave as specified.</strong> The model&rsquo;s principal mechanisms are worked through in
          Section 3.3 and Section 4, where they can be followed by hand: derivation and its extension, forecasting
          and its combination over a job, at their centres, eligibility, and the contract and its handover. Products&rsquo;
          values on arcs, categorical metrics, the reading of a job&rsquo;s forecast at <M>{"r"}</M> and the recomputed
          forecasts of a re-issued contract are specified but not worked.
        </p>
        <p>
          <strong>The data it needs is largely recorded already.</strong> Apart from the trace, the model&rsquo;s
          inputs are held in systems an organisation typically keeps: agents and their qualifications in human resources
          and learning systems, their availability in workforce management, materials in inventory and supply-chain
          systems, tools in asset maintenance systems and the master specification in product configuration. The
          trace is the one input recorded for each project. In manufacturing, execution systems record much of it.
          Elsewhere it may be logged by hand, or read from the signals of software, tools and vehicles, as the wall
          frame&rsquo;s nail gun is read.
        </p>

        <h3>Data and method</h3>
        <p>
          The model was built over fourteen sources, each from a different domain, from IT projects and house building
          to hospital care, federal civil cases and batch manufacturing. Each was translated into the model&rsquo;s
          objects, its master inferred from the source&rsquo;s workflow, the rules the work follows, the projects&rsquo;
          own plans or the order the projects take, and each project&rsquo;s selection fixed, read back from the steps
          that ran, or extended by findings. Each step is forecast from its past records, accumulated along the
          project&rsquo;s process by Monte Carlo sampling, and scored against the whole project&rsquo;s forecast from past projects&rsquo;
          totals, a reference class forecast. The typical error is the median absolute difference between the actual
          value and the forecast at <M>{"r"}</M> = 0.5, as a share of the forecast, and a forecast is calibrated where
          the share of projects over it at <M>{"r"}</M> = 0.8 is within chance of 0.20. Forecasts are tested forward
          in time where the dates are real, and leave-one-out otherwise. Four sources&rsquo; reports are verified,
          DSLIB IT and DSLIB construction <Cite id="batselier2015" />, a machine shop <Cite id="levy2014" /> and
          Moodle <Cite id="tawosi2022" />, and those for MIMIC-IV <Cite id="johnson2024mimic" /> and blueprint proofs in
          Lean <Cite id="etp-blueprints" /> are preliminary. Each source&rsquo;s report, and a central report combining them, are
          supplementary material.
        </p>

        <h3>Findings</h3>
        <p>
          Each claim, with the sources that test it and how far each shows it, is tabled by stage of dynamic
          scheduling in the central report, in the supplementary material.
        </p>
        {/* Figures drawn from the central report's findings; update once the reports are final. */}
        <h4>Plan</h4>
        <p>
          Every source was translated into the model&rsquo;s objects, each project&rsquo;s selection deriving the
          steps recorded for it, from one distinct process in a source to 172. Since the specifications are built
          from the records, this shows the objects hold the data, not that a specification written beforehand
          selects the right process.
        </p>
        <h4>Forecasting and risk</h4>
        <p>
          The forecasts are calibrated within chance leave-one-out in MIMIC-IV, DSLIB construction, the machine shop and DSLIB
          IT, and forward in time in the pickups, the tablets and the mines&rsquo; days; the mines&rsquo; hours run
          cautious. Forward in time, the past holds only the projects already ended, so the long ones are missing
          from it and the rest run over, a little in Moodle and the loans, much in the courts, the outbreaks, SF
          buildings and the mapping, the reference class forecast as far off or further; leave-one-out, each is near
          calibrated. The steps learn also from the finished steps of projects still running: learning only from
          finished projects, as the reference class forecast must, would take SF buildings from 104% to 135% and the
          mines from 0.25 to 0.31 over at <M>{"r"}</M> = 0.8. Where paths converge, sampling them
          brings DSLIB construction to 0.19 over, against 0.31 for the critical path of medians, and DSLIB IT to
          0.24, against 0.42. Descriptors help where they drive the work (the tablets&rsquo; Production 3% against the plain
          median&rsquo;s 53%, the machine shop&rsquo;s Round grinding 44% against 70%, MIMIC-IV&rsquo;s Bedside care
          and samples 47% against 77%, by case type) and hurt where they do not, as the loans&rsquo; amount. Steps in fewer than five
          projects forecast erratically, sometimes exactly and sometimes several times off: 6 of 14 are off by more
          than 100%, against 1 of 13 in five to nine; nearly all are DSLIB&rsquo;s. Standard statistical techniques
          in place of the fit add little, a point or two either way, except where a plan carries what the records
          lack, as DSLIB construction&rsquo;s plan scaled by past overruns, and pooling with everyone&rsquo;s records
          hurts where projects are few and unlike, DSLIB IT 29% to 46%.
        </p>
        <p>
          Context alone helps where it bears on the work or stands for it. MIMIC-IV&rsquo;s hour takes the
          neurologist&rsquo;s Discharge or transfer to 53%, against 91% for its placebo, Moodle&rsquo;s weekday its Testing from 80% to 55% and the loans&rsquo; hour
          their leads to 82%, against 93% for its placebos. The last two
          hold within each agent&rsquo;s own records, so are the time&rsquo;s, not who works then. Elsewhere the hour
          and the season differ within an agent&rsquo;s records, but too little to sharpen the forecast. Added to the
          descriptors, a context mostly adds nothing, as agents follow the case. The mines&rsquo;
          offices (41% to 38% in hours) add only alongside them, and the courts&rsquo; judges, assigned at random,
          nothing. Criteria on performance admit agents who overrun less in eight of the nine sources that test
          them.
        </p>
        <h4>Control</h4>
        <p>
          Forecasts updated as steps complete beat the whole project&rsquo;s given the time or cost so far in eight of
          nine sources, in some only late, the machine shop most (32% against 53% after one step, closer in 82
          projects against 32). Against earned value, the model is level on DSLIB construction and holds mid-way, where the cost performance
          index carries early overruns forward. On DSLIB IT, forecast from thirteen unlike projects, it is behind at
          the first period (21% against 13%) and level after. Telemetry sharpens the forecast where it counts toward a
          known end, as the tablet press&rsquo;s output against the batch size, and deviations read across a project
          foreshadow its overrun better than a single step&rsquo;s.
        </p>

        <h3>Limits</h3>
        <p>What the sources record limits what they can test.</p>
        <ul>
          <li>
            <strong>Descriptors.</strong> Several sources record attributes that serve as descriptors, but in none are
            they comprehensive.
          </li>
          <li>
            <strong>Confounding.</strong> Contexts follow the case, as where one nurse handles most of one kind of
            case, so their effects are associations, told apart only where assignment is random, as of the
            courts&rsquo; judges.
          </li>
          <li>
            <strong>Steps within a job.</strong> Most sources time the work at one step per job, so none gives a job
            broken into steps as Section 3&rsquo;s conventions set out.
          </li>
          <li>
            <strong>Products between jobs.</strong> Few sources record what passes between jobs, so most arcs are
            inferred from the order in which steps occur, or reasoned.
          </li>
          <li>
            <strong>Extension.</strong> Selections deepen during execution, but what drove each extension goes
            unrecorded.
          </li>
          <li>
            <strong>Telemetry.</strong> Some records are made by machine (the tablet press&rsquo;s count, the bedside
            monitors&rsquo; vitals in intensive care), but in no source comprehensively: agents, tools and materials
            are not recorded by tag or sensor as they are used.
          </li>
          <li>
            <strong>Typed-in records.</strong> Many records appear to be typed in after the fact, so their values bunch and
            their order is weak evidence.
          </li>
          <li>
            <strong>Exposure from the start.</strong> In nearly all sources an agent&rsquo;s count of executions
            starts with the data rather than with their first work, and no source records a criterion in force.
          </li>
          <li>
            <strong>Choice against a contract.</strong> Agents self-select in some sources (HOT&rsquo;s volunteers,
            Moodle&rsquo;s developers), but none records a choice made against a contract&rsquo;s forecasts.
          </li>
        </ul>
      </Rev>
    </>
  );
}
