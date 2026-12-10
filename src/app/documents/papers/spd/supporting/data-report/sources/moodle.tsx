import { Cite, Figure } from '@/components/paper';
import { built, none, type Source } from './helpers';
import processImage from '../sourceimages/moodle-process.png';

export const moodle: Source = {
    name: 'Moodle (TAWOS)', slug: 'Moodle', doc: 'spd-data-moodle',
    modes: ['workflow', 'observed', 'ran', 'before'],
    contexts: {
      agent: { status: 'partial', error: 77, over: 0.22, note: 'At Testing, the Tester’s own records, over all 2,000 of its records, against 82% without them (most for Testers with 5 to 20 past records there, 64% against 77%); Integration review 70% against 69%; Development and Peer review within two points. Unknown at the start, so the whole project cannot use it.' },
      weekday: { status: 'tested', error: 55, over: 0.23, note: 'At Testing, against 80% without it; Integration review 52% against 66%; a random weekday changes nothing. Unknown at the start, so the whole project stays at 60%.' },
      tool: none('Not recorded.'),
      material: none('Not recorded.'),
    },
    checklist: {
      ...built('16,400', 4),
      forecasting: { status: 'tested', error: 60, over: 0.23, note: 'Near calibrated forward in time, within the folds’ margin. Reference class forecast 62%.' },
      thinning: { status: 'tested', error: 73, over: 0.21, note: 'From 10 past projects; from all, 71%; the reference class forecast from the same 10 (91%, 0.31 over), from all 68%.' },
      selection: { status: 'partial', error: 60, over: 0.23, note: 'The process baseline; the reference class forecast 62%, 0.27 over.' },
      'metric-kind': none('Every metric recorded is a time.'),
      materials: none('Not recorded.'),
      dependent: none('Work, wait and turnaround are measured apart; none is set during the work.'),
      'context-tool': none('Not recorded.'),
      'context-material': none('Not recorded.'),
      'exposure-level': { status: 'partial', na: ['error', 'over'], note: 'Testers 7.2% quicker at Testing per doubling of exposure; not the other jobs.' },
      pooled: { status: 'partial', error: 78, over: 0.21, note: 'At Testing, own and everyone’s mixed (k = 20), over all 2,000 of its records, against 82% from everyone’s alone; Integration review 69% each; within a point of the better of the two at every step.' },
      transfer: none('One project type.'),
      unimodal: { status: 'partial', na: ['error', 'over'], note: 'Development’s second mode goes with the descriptors, Testing’s with the weekday.' },
      'along-paths': none('The steps run in turn, so the path and the sum agree.'),
      floors: { status: 'partial', over: 0.28, na: ['error'], note: 'On performance with its risk, admitted agents, against the excluded’s 0.39, beyond 49 of 50 placebos and resampling agents; on the typical value likewise (0.27 against 0.39); on exposure, no gain beyond chance. Against forecasts that know the agent, the gain goes (0.34 against 0.28).' },
      contracts: { status: 'tested', note: 'Calibrated overall, 0.19 over at r = 0.8; from the eligible agents’ records, the same (85% either way).' },
      'job-whole': { status: 'tested', note: 'Continuing one’s own work 0.41 times as long, faster for 70%.' },
      selfselect: { status: 'partial', note: 'Of the Developments with an assignment recorded, 5,188 self-assigned and 382 assigned by another.' },
      extension: { status: 'tested', note: 'Every step and order kept in all 16,400.' },
      'next-node': { status: 'tested', note: 'Brier skill 0.65.' },
      reforecast: { status: 'tested', error: 53, over: 0.15, note: 'The time still to come after one step, against the whole project given the time spent (0.09 over), closer in 341 of 500; after two 62% against 79%, after three 66% against 86%. The remaining steps forecast whole do as well: the gain is knowing which remain. Reference class forecast 64%.' },
      downstream: { status: 'tested', na: ['error', 'over'], note: 'At Peer review, the Developer accounts for 6.6% of its variation, each Peer reviewer’s own tendency taken out, persistent (0.39).' },
      'progress-telemetry': none('Not recorded.'),
      'selfselect-choice': { status: 'not shown', note: 'Developers do not pick the kinds of project they are faster at (51%).' },
      'selfselect-outcome': { status: 'tested', note: 'Self-assigned projects 0.19 over their forecast at r = 0.8, assigned 0.30; within like projects 11 points less.' },
      allocation: { status: 'partial', note: 'The top pick did 25 of 937 jobs scored, within like cases 0.09 times the others, no placebo as quick, resampling agents 0.04 to 0.20; but few jobs, and an association.' },
      'selfselect-bias': { status: 'partial', note: 'Assigned projects forecast from self-assigned records alone run a little short (1.10 times, against 1.04 from the whole past).' },
      descriptors: none('Story points on 5% of projects only.'),
      'descriptors-categorical': { status: 'not shown', error: 60, over: 0.24, note: 'Type and priority, against the baseline’s 60%; the Component, named, 64% with or without, on another sample. Reference class forecast 62%.' },
      'context-hour': { status: 'not shown', error: 89, over: 0.24, note: 'At Testing, against 82% without it; the hour helps at none of the four steps, its placebo 81% at Testing.' },
      'context-spread': { status: 'not shown', na: ['error', 'over'], note: 'On work, neither the weekday’s nor the month’s spread persists (+0.10, +0.05).' },
      'context-apart': { status: 'tested', na: ['error', 'over'], note: 'The weekday holds within each Tester’s own records, so it is the time’s, not who works then. Within the week and kind of issue, Testers and Peer reviewers differ stably (+0.75, +0.56 across halves, beyond the shuffles); Developers and Integrators not shown.' },
      'cold-start': none('No plan recorded.'),
      merge: none('The steps run in turn, so no paths meet.'),
      'sum-percentiles': { status: 'not shown', error: 60, over: 0.24, note: 'Accumulated; the steps’ r = 0.8 values summed agree with it (1.05 times, 0.23 over).' },
      correlated: { status: 'not shown', error: 60, over: 0.22, note: 'A fitted correlation (0.10), without it the steps independent, 59% (0.22 over); they barely run long together.' },
      interaction: { status: 'not shown', na: ['error', 'over'], note: 'No link between a project’s error and its distinct nodes (−0.04).' },
      reissue: none('Each job holds one step.'),
      'extension-effects': none('Rework is left out, so no step is added by a finding.'),
      'progress-outputs': none('No step waits on inputs arriving apart.'),
      deviations: { status: 'not shown', note: 'At half-way, neither flag foretells the steps still to come running over (18% summed, 17% single, against 17%).' },
    },
    source: (
      <p>
        TAWOS v1.1 <Cite id="tawosi2022" /> holds the issue trackers of 39 open-source projects. The Moodle
        project&rsquo;s tracker (MDL) holds 66,741 issues, each status change timestamped by the tracker. The
        source was chosen because Moodle&rsquo;s statuses form a workflow every change to its code follows, shared
        by several roles, with each stage&rsquo;s waiting and work timed apart, and because its developers,
        reviewers, integrators and testers take their work from queues.
      </p>
    ),
    quality: (
      <ul>
        <li>
          <strong>Timed by the tracker.</strong> Status changes are timestamped by the tracker as they are made, and
          the hours do not bunch on round numbers.
        </li>
        <li>
          <strong>Elapsed, not worked.</strong> Time in a status runs through nights and weekends, and an issue
          left in progress while its agent works on others counts the whole time, so in progress is nearer the work
          than waiting is, not hours worked.
        </li>
      </ul>
    ),
    gaps: ['G1', 'G2', 'G3', 'G4', 'G6', 'G7', 'G8'],
    limits: ['L1'],
    wanted: (
      <Figure table caption="Examples of key descriptors (G1) the tracker does not record, each known when an issue is filed or its patch first submitted, with the node it would be bound to and the steps it would inform.">
        <table>
          <thead>
            <tr><th>Descriptor</th><th>Kind</th><th>Node</th><th>Steps it would inform</th></tr>
          </thead>
          <tbody>
            <tr><td>Versions affected</td><td>numerical</td><td>Change</td><td>Development, Integration review, Testing</td></tr>
            <tr><td>Security fix</td><td>categorical</td><td>Change</td><td>Peer review, Integration review, Testing</td></tr>
            <tr><td>Stable branches the fix goes into</td><td>numerical</td><td>Change</td><td>Integration review, Testing</td></tr>
            <tr><td>Test steps written for the tester</td><td>numerical</td><td>Change</td><td>Testing</td></tr>
            <tr><td>Database upgrade needed</td><td>categorical</td><td>Change</td><td>Integration review, Testing</td></tr>
          </tbody>
        </table>
      </Figure>
    ),
    preparation: (
      <p>
        The issues created from 2011 to 2018 that reached both integration review and testing, the workflow&rsquo;s
        required stages, were used: 16,400. The rest, closed without a change to the code or begun before the
        workflow, were left out. Each stage has a waiting status and an in-progress status, and gives one record per
        metric: its work, the hours in progress; its wait, the hours waiting before it; and its turnaround, the two
        summed. Each record is dated by the stage&rsquo;s first entry and attributed to whoever moved the issue into
        progress there. There are 154,857 records and 236 agents (192 developers, 162 peer reviewers, 16
        integrators and 75 testers), identified within Moodle only.
      </p>
    ),
    authoring: {
      process: (
        <p>
          The master process was taken from Moodle&rsquo;s workflow (M1) and the order the issues take (M4), as the
          coverage report labels them: 4 steps (Development, Peer review, Integration review and Testing), each in a
          job of its own (Developer, Peer reviewer, Integrator and Tester), with turnaround, work and wait as metrics.
          The 8 arcs follow the workflow, the Issue entering from outside at whichever of the first three steps it
          reaches first.
        </p>
      ),
      specification: (
        <p>
          The source records no specification, so one was inferred from the stages the issues pass through: the Change an issue asks for, with
          its type and priority as categorical descriptors and its story points a numerical one, bound where the issue
          was estimated (901 issues), bringing Integration review and Testing; its Patch, with two optional parts, the
          Code written in the tracker and its Review; and the Component it is filed against, named as a categorical
          descriptor. Each project&rsquo;s selection was read back from the stages it reached (S1): 4 distinct
          selections in all.
        </p>
      ),
      choices: (
        <p>
          Issues loop, back from peer review to development or out of testing, and the master has no loops, so the
          first pass of each stage was taken and later passes left out, so rework is not counted. A stage first in
          progress only after a later stage began is rework whose first pass was not logged, and was left out (4,578
          developments and 67 peer reviews). In the master, the Development and Peer review steps are optional, as many patches reach review
          or integration without them logged (development in 6,736 issues, peer review in 12,083). Integration review
          and Testing are forecast in the context of the weekday each became ready.
        </p>
      ),
      records: (
        <p>
          No step began before one the process puts ahead of it, and every project kept every step and order as its
          selection grew.
        </p>
      ),
    },
    appendix: (
      <>
        <h2>Appendix A: The master process</h2>
        <Figure caption="The master process: each step in its job's lane, the products passed between steps named on the arcs; solid arcs within a job, dashed between jobs, recorded in colour, reasoned in grey.">
          <img src={processImage} alt="Moodle's master process" style={{ width: '100%', height: 'auto' }} />
        </Figure>
      </>
    ),
    metric: 'Turnaround',
    scoring: (
      <p>
        The projects were forecast forward in time, in blocks of six months of filing from 2011 to 2018, each from
        the records ended before its block began; 500 were tested, evenly spaced, and every project once without the
        sample. The reference class forecast matches on the issue&rsquo;s type and priority. The whole
        project is scored without context, as Integration review&rsquo;s and Testing&rsquo;s weekdays are known only
        once those steps are ready; the context is scored at the step. Turnaround runs along the paths, 0.87 of a
        project&rsquo;s span (median), the time between steps not recorded.
      </p>
    ),
    findings: {
      Plan: (
        <>
        <p>
          Every agent eligible, each job&rsquo;s contract forecast from the first half of the dates is calibrated on
          the second for whoever took the job, Peer reviewer&rsquo;s optimistic (0.39) and Integrator&rsquo;s
          cautious (0.09). A step after the same agent&rsquo;s previous step in the project goes much faster than
          after another&rsquo;s, within like projects too. Developers, who choose most of their projects, do not pick
          the kinds they are faster at, but what they choose goes better, within like projects too. Their records
          make the work look a little faster than assigned work is. Ranking the agents eligible for each job by
          their forecast from the trace, the top pick took far less time than the others within like cases, where
          none of 50 picks drawn at random is as quick, and the interval stays clear of none when the 27 agents who
          did the work are resampled rather than the jobs. The top pick&rsquo;s jobs run
          over their forecast at <em>r</em> = 0.8 about as often (0.40 against 0.36). This rests on few jobs, and
          since the trace did not choose who took the work, it is an association.
        </p>
        <p>
          Where two or more developers assigned an issue to themselves before work began (123 of 5,118
          developments), it took 3.45 times as long as uncontested ones within like issues (slower in 9 of 11 groups,
          p 0.07), and the one who kept it was the trace&rsquo;s better pick only by chance (9 of 18). But the
          contested issues were the harder ones before anyone claimed them, estimated at 2.60 times their like
          issues&rsquo; story points, and slower for everyone after, their other jobs done by others 1.80 times
          within like issues. Hardness goes with the contention; the contest is not shown to add to it, and the log
          cannot tell a contest from an agreed handover.
        </p>
        </>
      ),
      'Forecasting & risk': (
        <>
          <p>
            The process baseline is a little ahead of the reference class forecast on the whole project, and on
            every project, 61% against 63%. Development and Peer review are near 100% at the step, and nothing
            recorded forecasts them; Integration review and Testing are 66% and 80%. Type and priority add nothing,
            nor do the Component and the story points. With few past projects the steps lead further.
          </p>
          <p>
            The weekday each step became ready sharpens Integration review and Testing markedly, calibration held, where a random weekday thinning the records alike changes nothing. It holds within each
            Tester&rsquo;s own records (9.3% of Testing&rsquo;s spread, against at most 0.3% for shuffles), so it is
            the release&rsquo;s weekly cycle, not who works when, and it is untied to the project&rsquo;s type and
            priority (Cramér&rsquo;s V 0.03). The month and the week are real within agents too, May and November,
            Moodle&rsquo;s release months, the fastest, but split the past records too finely to sharpen the forecast.
            The hour helps at no step, Testing worse with it.
          </p>
          <p>
            The agent&rsquo;s own records help a little at Testing, most for Testers with a handful of past records
            there, and nothing at the other steps. Testers get quicker with exposure, the interval just clear of
            none. On performance with its risk, a floor admits agents who overrun the model&rsquo;s forecast less, the
            forecast already reading the kind of work. One of 50 placebos admitting as many at random does as well,
            and resampling agents the gap stays clear of zero (+0.03 to +0.20). A floor on the typical value does as
            well, no placebo as good, and one on exposure is not shown beyond chance (19 placebos of 50 as good).
            Against forecasts that know the agent the floor&rsquo;s gain goes, the agent&rsquo;s own records already
            carrying what it would.
          </p>
          <p>
            Each week a pool of about three integrators, and of testers, shares the work close to evenly by issue, so
            within one week and one kind of issue who takes it comes nearer chance. There, Testers differ stably:
            their order holds across the halves of the dates (on 15 Testers, 1 of 199 shuffles as high), and
            Peer reviewers&rsquo; too (on 20, no shuffle of 200 as high). Developers&rsquo; (+0.30 on 14) and
            Integrators&rsquo; (on 5) do not clear the shuffles. Since agents record their own status changes, part
            of a difference may be how promptly they record.
          </p>
        </>
      ),
      Control: (
        <>
          <p>
            During progress, the turnaround still to come is forecast from the steps that remain closer than the
            whole project given the time spent, and more so as the work goes on (closer in 359 of 417 projects after
            two steps and 147 of 152 after three). The gain is knowing which steps remain:
            those steps forecast whole, from the past projects that ran them, do as well (253 against 247 after one
            step). The project&rsquo;s own record, carried
            into the steps still to do, does slight harm. With half a project&rsquo;s steps done, neither a summed nor a
            single step&rsquo;s overrun foretells the steps still to come running over their own forecast.
          </p>
          <p>
            The chance of a further node, read from the projects with the same selection so far, beats the base
            rate. The Developer bears on Peer review, done by another, each Peer reviewer&rsquo;s own tendency taken
            out, and persistently between the halves of the dates.
          </p>
        </>
      ),
    },
};
