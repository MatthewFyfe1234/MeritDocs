import { Cite, Figure } from '@/components/paper';
import { built, none, type Source } from './helpers';

export const moodle: Source = {
    name: 'Moodle (TAWOS)', slug: 'Moodle', doc: 'spd-data-moodle',
    modes: ['workflow', 'observed', 'ran', 'before'],
    contexts: {
      agent: { status: 'partial', error: 77, over: 0.22, from: 82, note: 'At Testing, the Tester’s own records, over all 2,000 of its records (most for Testers with 5 to 20 past records there, 64% against 77%); Integration review 70% against 69%; Development and Peer review within two points. Unknown at the start, so the whole project cannot use it.' },
      weekday: { status: 'tested', error: 55, over: 0.23, from: 80, note: 'At Testing; Integration review 52% against 66%; a random weekday changes nothing. Unknown at the start, so the whole project stays at 60%.' },
      tool: none('Not recorded.'),
      material: none('Not recorded.'),
    },
    checklist: {
      ...built('16,400', 4),
      forecasting: { status: 'tested', error: 60, over: 0.24, ref: 62, na: ['from'], note: 'A little over forward in time, within the folds’ margin.' },
      thinning: { status: 'tested', error: 73, over: 0.21, from: 71, ref: 91, note: 'From 10 past projects; without it, from all; the reference class forecast from the same 10 (0.31 over), from all 68%.' },
      selection: { status: 'partial', error: 60, over: 0.24, ref: 62, na: ['from'], note: 'The process baseline; the reference class forecast 0.27 over.' },
      'metric-kind': none('Every metric recorded is a time.'),
      materials: none('Not recorded.'),
      dependent: none('Work, wait and turnaround are measured apart; none is set during the work.'),
      'context-tool': none('Not recorded.'),
      'context-material': none('Not recorded.'),
      'exposure-level': { status: 'partial', na: ['error', 'over', 'from'], note: 'Testers 6.7% quicker at Testing per doubling of exposure; not the other jobs.' },
      pooled: { status: 'partial', error: 78, over: 0.21, from: 82, note: 'At Testing, own and everyone’s mixed (k = 20), over all 2,000 of its records; Integration review 69% each; within a point of the better of the two at every step.' },
      transfer: none('One project type.'),
      unimodal: { status: 'partial', na: ['error', 'over', 'from'], note: 'Development’s second mode goes with the descriptors, Testing’s with the weekday.' },
      'along-paths': none('The steps run in turn, so the path and the sum agree.'),
      floors: { status: 'tested', over: 0.23, na: ['error', 'from'], note: 'On performance with its risk, admitted agents, against the excluded’s 0.42, beyond each of 50 placebos and against like cases; on the typical value and on exposure, no gain beyond chance.' },
      contracts: { status: 'tested', note: 'Calibrated overall, 0.19 over at r = 0.8; from the eligible agents’ records, closer on 589 jobs against 427, too little to move the error.' },
      'job-whole': { status: 'tested', note: 'Continuing one’s own work 0.40 times as long, faster for 70%.' },
      selfselect: { status: 'partial', note: 'Of the Developments with an assignment recorded, 5,188 self-assigned and 382 assigned by another.' },
      extension: { status: 'tested', note: 'Every step and order kept in all 16,400.' },
      'next-node': { status: 'tested', note: 'Brier skill 0.65.' },
      reforecast: { status: 'tested', error: 53, over: 0.15, ref: 64, na: ['from'], note: 'The time still to come after one step, against the whole project given the time spent (0.09 over), closer in 342 of 500; after two 62% against 79%, after three 65% against 86%. The remaining steps forecast whole do as well: the gain is knowing which remain.' },
      downstream: { status: 'tested', na: ['error', 'over', 'from'], note: 'At Peer review, the Developer accounts for 5.5% of its variation, each Peer reviewer’s own tendency taken out, persistent (0.51).' },
      'progress-telemetry': none('Not recorded.'),
      'selfselect-choice': { status: 'not shown', note: 'Developers do not pick the kinds of project they are faster at (51%).' },
      'selfselect-outcome': { status: 'tested', note: 'Self-assigned projects 0.19 over their forecast at r = 0.8, assigned 0.30; within like projects 11 points less.' },
      allocation: { status: 'partial', note: 'The top pick did 188 jobs, within like cases 0.16 times the others (15 groups of 19), a random pick nothing; but resampling agents the interval reaches no difference (0.05 to 3.74), over r = 0.8 more often (0.40 against 0.29), and an association.' },
      'selfselect-bias': { status: 'partial', note: 'Assigned projects forecast from self-assigned records alone run a little short (1.10 times, against 1.04 from the whole past).' },
      descriptors: none('Story points on 5% of projects only.'),
      'descriptors-categorical': { status: 'not shown', error: 60, over: 0.24, from: 60, ref: 62, note: 'Type and priority; the Component, named, 64% with or without, on another sample.' },
      'context-hour': { status: 'not shown', error: 89, over: 0.24, from: 82, note: 'At Testing; the hour helps at none of the four steps, its placebo 81% at Testing.' },
      'context-spread': { status: 'not shown', na: ['error', 'over', 'from'], note: 'Neither the weekday’s nor the month’s spread persists (+0.22, +0.01).' },
      'context-apart': { status: 'tested', na: ['error', 'over', 'from'], note: 'The weekday holds within each Tester’s own records, so it is the time’s, not who works then. Within the week and kind of issue, Testers and Peer reviewers differ stably (+0.79, +0.57 across halves, beyond the shuffles); Developers and Integrators not shown.' },
      'cold-start': none('No plan recorded.'),
      merge: none('The steps run in turn, so no paths meet.'),
      'sum-percentiles': { status: 'not shown', error: 60, over: 0.24, na: ['from', 'ref'], note: 'Accumulated; the steps’ r = 0.8 values summed agree with it (1.05 times, 0.23 over).' },
      correlated: { status: 'not shown', error: 60, over: 0.22, from: 59, na: ['ref'], note: 'A fitted correlation (0.10), without it the steps independent (0.22 over); they barely run long together.' },
      interaction: { status: 'not shown', na: ['error', 'over', 'from', 'ref'], note: 'No link between a project’s error and its distinct nodes (−0.04).' },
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
    limits: ['L1', 'L3'],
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
          The specification was inferred from the stages the issues pass through: the Change an issue asks for, with
          its type and priority as categorical descriptors and its story points a numerical one, bound where the issue
          was estimated (901 issues), bringing Integration review and Testing; its Patch, with two optional parts, the
          Code written in the tracker and its Review; and the Component it is filed against, named as a categorical
          descriptor. Each project&rsquo;s selection was read back from the stages it reached (S1): 4 distinct
          selections, deriving 4 distinct processes.
        </p>
      ),
      choices: (
        <p>
          Issues loop, back from peer review to development or out of testing, and the master has no loops, so the
          first pass of each stage was taken and later passes left out, so rework is not counted. A stage first in
          progress only after a later stage began is rework whose first pass was not logged, and was left out (4,578
          developments and 67 peer reviews). Development and Peer review are optional, as many patches reach review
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
    scoring: (
      <p>
        The projects were forecast forward in time, in blocks of six months of filing from 2011 to 2018, each from
        the records ended before its block began; 500 were tested, evenly spaced, and every project once without the
        sample. The model is set against the process baseline, each step against the plain median of its past
        records, and the whole project against the reference class forecast on its type and priority. The whole
        project is scored without context, as Integration review&rsquo;s and Testing&rsquo;s weekdays are known only
        once those steps are ready; the context is scored at the step. Turnaround runs along the paths, 0.87 of a
        project&rsquo;s span (median), the time between steps not recorded. The typical error and calibration are as
        the coverage report defines them (its Section 3.3).
      </p>
    ),
    findings: {
      Plan: (
        <>
        <p>
          Every agent eligible, each job&rsquo;s contract forecast from the first half of the dates is calibrated on
          the second for whoever took the job (0.19 over at <em>r</em> = 0.8), Peer reviewer&rsquo;s optimistic
          (0.39) and Integrator&rsquo;s cautious (0.09). A step after the same agent&rsquo;s previous step in the
          project takes 0.40 times as long as after another&rsquo;s, faster for 70% of agents, within like projects
          too. Developers, who choose most of their projects (5,188 against 382 assigned by another), do not pick the
          kinds they are faster at (51%), but what they choose goes better: self-assigned projects run over their
          forecast at <em>r</em> = 0.8 in 0.19 of cases, assigned ones in 0.30, 11 points apart within like projects.
          Their records make the work look a little faster than assigned work is: assigned projects forecast from them
          alone run 1.10 times the forecast, against 1.04 from the whole past. Ranking the agents eligible for each job
          by their forecast from the trace, the top pick did 188 of 24,013 jobs, and took 0.16 times as long as the
          others within like cases, quicker in 15 of 19 groups (p 0.02), where a pick drawn at random shows nothing.
          The same issues&rsquo; other jobs are level within like cases, so the gain is the agent&rsquo;s, not an
          easier issue. But a few agents carry it: resampling the 91 agents who did the work, not the jobs, the
          interval is 0.05 to 3.74 times. The top pick&rsquo;s jobs run over their forecast at <em>r</em> = 0.8 more
          often (0.40 against 0.29), quicker typically with a longer tail, and since the trace did not choose who took
          the work, this is a suggestive association.
        </p>
        <p>
          Where two or more developers assigned an issue to themselves before work began (121 of 5,057
          developments), it took 3.08 times as long as uncontested ones within like issues (slower in 9 of 11 groups,
          p 0.07), and the one who kept it was the trace&rsquo;s better pick only by chance (40 of 83). But the
          contested issues were the harder ones before anyone claimed them, estimated at 2.60 times their like
          issues&rsquo; story points, and slower for everyone after, their other jobs done by others 1.47 times
          within like issues. Hardness goes with the contention; the contest is not shown to add to it, and the log
          cannot tell a contest from an agreed handover.
        </p>
        </>
      ),
      'Forecasting & risk': (
        <>
          <p>
            The process baseline, each step from its past records with neither descriptors nor context, is 60% on the
            whole project (0.24 over at <em>r</em> = 0.8), against the reference class forecast&rsquo;s 62% (0.27);
            on every project, 61% against 63%. Development and Peer review are near 100% at the step, and nothing
            recorded forecasts them; Integration review and Testing are 66% and 80%. Type and priority add nothing,
            nor do the Component and the story points (64% with or without). With few past projects the steps lead
            further (73% against 91% from 10).
          </p>
          <p>
            The weekday each step became ready takes Integration review from 66% to 52% and Testing from 80% to 55%,
            calibration held, where a random weekday thinning the records alike changes nothing. It holds within each
            Tester&rsquo;s own records (9.3% of Testing&rsquo;s spread, against at most 0.3% for shuffles), so it is
            the release&rsquo;s weekly cycle, not who works when, and it is untied to the project&rsquo;s type and
            priority (Cramér&rsquo;s V 0.03). The month and the week are real within agents too, May and November,
            Moodle&rsquo;s release months, the fastest, but split the past records too finely to sharpen the forecast.
            The hour helps at no step, Testing worse with it (89% against 82%).
          </p>
          <p>
            The agent&rsquo;s own records help a little at Testing, 82% to 77% over all its records, most for Testers
            with a handful of past records there (77% to 64%), and nothing at the other steps. Testers get quicker
            with exposure (6.7% per doubling, the interval just clear of none). On performance with its risk, a floor
            admits agents who overrun less (0.23 against 0.42 over at <em>r</em> = 0.8), and not by choosing easier
            projects: against like cases, the same type and priority at the step, 0.22 against 0.41, and a random
            placebo admitting as many gains nothing: none of 50 does as well, and resampling agents the gap stays
            clear of zero (+0.09 to +0.27). A floor on the typical value gains nothing, and one on exposure is not
            shown beyond chance (10 placebos of 50 as good).
          </p>
          <p>
            Each week a pool of about three integrators, and of testers, shares the work close to evenly by issue, so
            within one week and one kind of issue who takes it comes nearer chance. There, Testers differ stably:
            their order holds across the halves of the dates (+0.79 on 15 Testers, no shuffle of 198 as high), and
            Peer reviewers&rsquo; too (+0.57 on 20, 3 of 200). Developers&rsquo; (+0.30 on 14) and
            Integrators&rsquo; (on 5) do not clear the shuffles. Since agents record their own status changes, part
            of a difference may be how promptly they record.
          </p>
        </>
      ),
      Control: (
        <>
          <p>
            During progress, the turnaround still to come is forecast from the steps that remain at 53% after one
            step, 62% after two and 65% after three, against the whole project given the time spent at 64%, 79% and
            86%, closer in 342 of 500, 359 of 417 and 147 of 152 projects. The gain is knowing which steps remain:
            those steps forecast whole, from the past projects that ran them, do as well (248 against 251 after one
            step). The project&rsquo;s own record, carried
            into the steps still to do, does slight harm. With half a project&rsquo;s steps done, neither a summed nor a
            single step&rsquo;s overrun foretells the steps still to come running over their own forecast at{' '}
            <em>r</em> = 0.8 (18% and 17%, against 17% overall).
          </p>
          <p>
            The chance of a further node, read from the projects with the same selection so far, beats the base rate
            (Brier skill 0.65). The Developer bears on Peer review, done by another: 5.5% of its variation between
            Developers, each Peer reviewer&rsquo;s own tendency taken out, persistent between the halves of the dates
            (0.51).
          </p>
        </>
      ),
    },
};
