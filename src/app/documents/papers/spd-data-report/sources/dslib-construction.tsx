import { Cite, Figure } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';

export const dslibConstruction: Source = {
    name: 'DSLIB construction', slug: 'DSLIB-Construction', doc: 'spd-data-dslib-construction',
    modes: ['plans', 'ran', 'before'],
    contexts: {
      agent: none('No resources recorded.'), tool: none('No resources recorded.'),
      material: none('No resources recorded.'), hour: none('Dated by day.'),
      weekday: none('The estate ran in five-day slots.'), deadline: none('None recorded.'),
    },
    checklist: {
      ...built('24', 36),
      ...assigned('No resources recorded.'),
      floors: none('No resources recorded.'),
      allocation: none('No resources recorded.'),
      forecasting: { status: 'tested', error: 62, over: 0.29, ref: 12, na: ['from'], note: 'Without the planned cost, a step cannot tell an apartment package from a house.' },
      descriptors: { status: 'tested', error: 5, over: 0.38, from: 62, na: ['ref'], note: 'Each step’s planned cost carries the size, but the range is too narrow; the reference class forecast reaches 15 of the 24 (Against reference class forecasting).' },
      unimodal: none('Too few records per step.'),
      'descriptors-categorical': none('None recorded.'),
      materials: none('None recorded.'),
      dependent: { status: 'not shown', error: 4, from: 4, ref: 13, na: ['over'], note: 'The cost still to come after five steps, given the cost so far; without it, the steps alone. The cost so far adds nothing.' },
      'exposure-level': none('No resources recorded.'),
      pooled: none('No resources recorded.'),
      transfer: { status: 'not shown', error: 2, over: 0.50, from: 32, na: ['ref'], note: 'The apartment packages from the houses’ shared steps, on the 2 every arm forecast, too few to tell; the houses lose nothing by the packages beside them (7% against 6%).' },
      contracts: { status: 'tested', note: 'Job totals too narrow, 0.28 over at r = 0.8 on 123 jobs; as running over together, 0.20.' },
      extension: none('Each project’s steps are fixed by its plan before the work.'),
      'extension-effects': none('Each project’s steps are fixed by its plan before the work.'),
      reissue: none('Each project’s steps are fixed by its plan before the work.'),
      reforecast: { status: 'tested', error: 5, ref: 12, na: ['over', 'from'], note: 'The cost still to come after one step, against the whole project given the cost so far; after 23, 3% against 36%. The final duration with the dated plan, against earned schedule, closer in 20 of 24 projects at the first tracking period, with hindsight of the other projects.' },
      downstream: none('No resources recorded.'),
      'progress-outputs': { status: 'not shown', na: ['error', 'over', 'from', 'ref'], note: 'Which inputs have arrived adds nothing beyond the time elapsed.' },
      'progress-telemetry': none('None recorded.'),
      deviations: { status: 'not shown', note: 'At half-way, neither flag followed by an overrun much above the 27% base (29% single, 33% summed).' },
      'job-whole': none('No resources recorded.'),
      'context-spread': none('No context recorded.'),
      'context-apart': none('No resources recorded.'),
      'cold-start': { status: 'partial', error: 13, over: 0.28, from: 17, na: ['ref'], note: 'Across the steps, the plan mixed with five projects’ records; without it, the records alone (0.36 over); the plan alone 11% (0.57). The mix gains calibration, not accuracy.' },
      'along-paths': { status: 'tested', error: 8, over: 0.12, from: 35, na: ['ref'], note: 'Duration along the process; without it, the steps’ sum (0.04 over).' },
      'sum-percentiles': { status: 'tested', over: 0.25, na: ['error', 'from', 'ref'], note: 'Accumulated; the steps’ r = 0.8 values summed too cautious (0.04 over, 1.09 times).' },
      correlated: { status: 'not shown', error: 5, over: 0.36, from: 5, na: ['ref'], note: 'The project’s cost, at the fitted correlation, which is zero, so as if unrelated (0.36 over); 0.14 only if the steps are assumed fully dependent.' },
      selfselect: none('No resources recorded.'),
      thinning: { status: 'partial', error: 8, over: 0.14, from: 7, ref: 2, note: 'Duration, from 10 past projects, forecasting 45 of 48 against the reference class forecast’s 22, figures on the 22 both forecast: the reference class closer but 0.32 over; without it, from all 23.' },
      selection: { status: 'partial', error: 4, over: 0.33, ref: 12, na: ['from'], note: 'On the 15 both forecast, the reference class forecast on the project’s total planned cost; the contractor’s plan, scaled by its past overrun, closer still (2%, on 19 of 24).' },
      'metric-kind': none('Both metrics are amounts.'),
      merge: { status: 'not shown', error: 7, over: 0.14, from: 7, na: ['ref'], note: 'The 221 converging steps, paths sampled; without it, the critical path of medians, as close and as often over (0.41 each, at the median).' },
      interaction: { status: 'not shown', na: ['error', 'over', 'from', 'ref'], note: 'No link between a project’s error and its distinct nodes (+0.05).' },
      'next-node': none('Each project’s steps are fixed by its plan before the work.'),
    },
    source: (
      <p>
        DSLIB v3.4 <Cite id="batselier2015" />, a library of real projects&rsquo; schedules, holds 163 construction
        projects, each a workbook of activities with planned and actual durations and costs, tracked over several
        periods. The source was chosen because it is built for project management research, records each
        activity&rsquo;s actual values against its plan, and carries the library&rsquo;s own earned value and
        earned schedule forecasts at each tracking period, so the model can be set against the established methods
        on the same projects.
      </p>
    ),
    quality: (
      <ul>
        <li>
          <strong>Rated authentic.</strong> DSLIB&rsquo;s builders rate the plans and progress records of the
          series as authentic.
        </li>
        <li>
          <strong>Durations in slots.</strong> Durations are whole days, 67% on multiples of five, the
          estate&rsquo;s five-day slots, so a duration reads the slot as much as the work.
        </li>
      </ul>
    ),
    preparation: (
      <p>
        Twenty-four of the 163 projects were used, the series one contractor submitted together (C2016-11 to 34),
        whose activities repeat across projects: four single houses built whole (C2016-11 to 14), the structural work
        of a fifth (C2016-15), the finishing of eleven houses on one estate (C2016-16 to 26), 24 activities in every
        estate house, and the eight work packages of an apartment building (C2016-27 to 34), four structural and four
        finishing. How far the projects left out fit the master is tested in Appendix B. Cost was taken as the metric,
        as the estate&rsquo;s durations ran to plan in fixed five-day slots while every project&rsquo;s costs were
        tracked and deviate; duration was kept for the order of the work. Variations in the activities&rsquo; names
        across projects were aligned, as listed in Appendix A, some by judgement where the names differ, as tiling
        taken as flooring, and each structural phase&rsquo;s activities taken as its one step. Each activity tracked
        gives one record per metric at its step, its actual cost and duration from the last tracking period, the
        duration its elapsed working days; an activity with no actuals gives none: 1,322 records in all. No resources
        are recorded: the trades do the work, unnamed.
      </p>
    ),
    gaps: ['G1', 'G3', 'G4', 'G5', 'G6', 'G7', 'G8'],
    limits: ['L2'],
    wanted: (
      <Figure table caption="Examples of key descriptors (G1) the schedules do not record, each known before a project starts, with the node it would be bound to and the steps it would inform.">
        <table>
          <thead>
            <tr><th>Descriptor</th><th>Kind</th><th>Node</th><th>Steps it would inform</th></tr>
          </thead>
          <tbody>
            <tr><td>Floor area</td><td>numerical</td><td>Building</td><td>Screed, Flooring, Plastering, Painting</td></tr>
            <tr><td>Number of storeys</td><td>numerical</td><td>Structure</td><td>Shell, Roof, Stairs</td></tr>
            <tr><td>Number of bathrooms</td><td>numerical</td><td>Sanitary and heating</td><td>Sanitary and heating, each phase and finishing</td></tr>
            <tr><td>Number of windows and outer doors</td><td>numerical</td><td>Envelope</td><td>Exterior joinery, Airtightness</td></tr>
            <tr><td>Heating system (heat pump, gas)</td><td>categorical</td><td>Sanitary and heating</td><td>Sanitary and heating, Underfloor heating, Opening electricity, gas and water</td></tr>
          </tbody>
        </table>
      </Figure>
    ),
    authoring: {
      process: (
        <p>
          The master process was taken from the projects&rsquo; schedules (M3, as the coverage report labels it):
          36 steps, the kinds of activity, in 13 jobs, one for each trade (Builder, Roofing, Exterior joinery, Site
          works, Painting, Ventilation, Sanitary and heating, Electrics, Plastering, Floors, Joinery, Kitchen and
          Utilities), with cost and duration as metrics. Of the 84 arcs, 40 are links the schedules record and 44
          were reasoned. Left out were the 19 recorded links that pass no product, those running backwards in the
          order the schedules mostly agree with, and those that jumped a step within a trade.
        </p>
      ),
      specification: (
        <p>
          The specification was inferred from the activities recorded: the Building and its parts, the Structure,
          the Envelope, the Plot, the services (Ventilation, Sanitary and heating, Electrics and Utility connections),
          the Walls and ceilings, the Floors, the Interior joinery, the Kitchen and the Painting, a trade&rsquo;s
          further fixes or surveys each an optional part of its own. Each step&rsquo;s planned cost is bound to the
          part it works on, and the Building to its total planned cost. Each project&rsquo;s selection was read back
          from the steps that ran (S1): an estate house derives the finishing, a single house the Structure and the
          finishing, C2016-15 the Structure alone, and each apartment package the Structure or the finishing it
          carries, 13 distinct selections deriving 13 distinct processes.
        </p>
      ),
      choices: (
        <p>
          Within a job, the steps follow the order the schedules mostly agree with. Between jobs, a link was kept
          where the later step works on, or needs, the earlier one&rsquo;s product, as the Wiring the plaster covers; a
          link that only sequences the work on site, as Electrics, finishing before Site works, passes no product and
          was left out.
        </p>
      ),
      records: (
        <p>
          A step began before one the process puts ahead of it in 21 of 650 project pairs, such as Floor insulation
          laid after Screed (4 of 17) and the electrics&rsquo; finish before the plumbing&rsquo;s (4 of 15); none
          against the reasoned arcs.
        </p>
      ),
    },
    scoring: (
      <p>
        Each project was forecast from the other twenty-three&rsquo;s records, leave-one-out, as all twenty-four were
        built in parallel from March 2016. The model is set against the process baseline, the model with neither
        descriptors nor context, each step against the plain median of its past records, and the whole project
        against the reference class forecast on its total planned cost and against the contractor&rsquo;s plan. Cost
        is the metric scored; duration is forecast along the master&rsquo;s paths for the order of the work. The
        typical error and calibration are as the coverage report defines them (its Section 3.3).
      </p>
    ),
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, its steps added as unrelated, gives totals too narrow (0.28 over at{' '}
          <em>r</em> = 0.8, on 123 jobs), as within a job the steps run over together; added as running together,
          0.20.
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The process baseline, each step from its past records with neither descriptors nor context, is 62% off, as
          without the planned cost a step cannot tell an apartment package from a house. Each step&rsquo;s planned
          cost, the one descriptor, takes the project to 5%, houses and packages alike, but its range is too narrow
          (9 of 24 over at <em>r</em> = 0.8, and 8 at 0.9). The reference class forecast on its total planned cost,
          unable to tell a package from a house, is 12% on the 15 it forecasts, against the model&rsquo;s 4%. The contractor&rsquo;s plan, scaled by the other projects&rsquo; median overrun,
          is closer still (2%, on 19 of 24), priced from the bill of quantities and quotes the library does not hold.
          All are low because the projects are alike: one contractor, eleven of them the same finishing on one
          estate, each step priced in a plan itself within 5% for most. The plan is not closer for the first batch,
          18% to 19% over plan in every house, which the model corrects. With no quantities recorded, no unit rate
          can be learnt, and the plan&rsquo;s price is what scales each step. Where the trace is empty, mixing the
          plan with the first few projects&rsquo; records gains calibration but not accuracy (13% after five
          projects, 0.28 over, against the plan alone at 11%, 0.57 over).
        </p>
        <p>
          Whether the apartment packages gain from the houses&rsquo; shared steps cannot be told from the 2 every arm
          forecast (2% against 32% from the packages alone); the houses lose nothing by the packages beside them.
          Over the whole project, the steps&rsquo; costs show no fitted correlation; assumed fully dependent, they are
          better calibrated (0.14 against 0.36 over at <em>r</em> = 0.8), at the same error.
        </p>
        <p>
          The model forecasts the projects&rsquo; duration along their paths at 7% (the baseline 14%). Their calendar
          runs longer (the paths 0.92 of the span, first start to last end), the apartment packages leaving time
          between their activities, blocks and floors waiting on each other, which passes no product and lies
          outside the model&rsquo;s scope; against the calendar the model is 25% off and short at <em>r</em> = 0.8
          in 0.46 of projects.
        </p>
      </>
      ),
      Control: (
      <>
        <p>
          In the comparisons during progress the model has hindsight. The projects ran in parallel, so the other
          projects&rsquo; final results, which it reads, were mostly not known at the time, where earned value and
          earned schedule read only the project so far.
        </p>
        <p>
          During progress, the cost still to come is forecast at 3% to 6% from the steps that remain, against a
          reference class forecast given the cost so far that degrades from 12% to 36% as the work goes on. Earned
          value adds to the cost so far the plan&rsquo;s remaining cost, scaled by the project&rsquo;s performance so
          far, where the model adds a forecast of each step still to do, read from the other projects&rsquo; records.
          Against earned value at the same checkpoints, the plan&rsquo;s cost still to do is best early (2% to 4%);
          earned value&rsquo;s performance index then carries early overruns forward and doubles its error mid-way (7%
          to 10%), where the model holds at 3% to 6%. At each project&rsquo;s tracking periods, against the earned
          value forecasts of the final cost recorded with it, the model leads at the second (1.7% against 4.0% by the
          cost performance index, closer in 16 of 24) and is level at the first and third, and the plan (PF = 1) is
          close throughout (0.0% to 3.0%). Over all the periods together, where the reference class forecast reaches
          (45 of 75 forecasts), the model&rsquo;s typical error is 1.7% against its 12.3%, closer in 37 against 8,
          though it runs over its forecast at <em>r</em> = 0.8 in 0.40. Twenty-four projects of one contractor make
          the results indicative only.
        </p>
        <p>
          The final duration was set against earned schedule at the same periods. Without the plan, earned schedule
          leads throughout, within about 1% against the model&rsquo;s 13% at the first. Given the dated plan it
          extends, the remaining planned days scaled by each step&rsquo;s ratio of actual to planned duration, read
          from the other projects, the model is closer in 20 of 24 projects at the first period and 21 of 23 at the
          third (0.7% against 1.1% at the second, 0.4% against 1.1% at the third), and 0.21 to 0.35 over at{' '}
          <em>r</em> = 0.8, where earned schedule&rsquo;s single date is overrun in nearly every project. At the
          fourth, on 4 projects, earned schedule leads (0.3% against 1.2%). Most of the gain is scaling the
          plan by the contractor&rsquo;s past overrun: one ratio pooled over every step is as close (0.2% to 0.3%),
          but too narrow (0.46 over), so the steps add calibration rather than accuracy.
        </p>
      </>
      ),
    },
    appendix: (
      <>
        <h2>Appendix A: Activity synonyms</h2>
        <p>Each step, and the activity names matched to it.</p>
        <ul>
          <li><strong>Ventilation, phase 1:</strong> f1 ventilatie, leidingen vent, leidingen ventilatie.</li>
          <li><strong>Ventilation, finishing:</strong> afw ventilatie, afwerken ventilatie.</li>
          <li><strong>Sanitary and heating, phase 1:</strong> f1 san/cv, leidingen san/cv/wp, leidingen san/wp/cv.</li>
          <li><strong>Sanitary and heating, finishing:</strong> afw san/cv, afwerken cv/wp, afwerken sanitair, bad en douche, bad &amp; douche.</li>
          <li><strong>Underfloor heating:</strong> vloerverwarming, leidingen vloerverwarming.</li>
          <li><strong>Electrics, phase 1:</strong> f1 elektr, leidingen electro.</li>
          <li><strong>Electrics, finishing:</strong> afw elektr, afwerken electro, verlichting, programmatie domotica.</li>
          <li><strong>Plastering:</strong> f1 pleister, plakwerken, voorbereiding+gyplat.</li>
          <li><strong>Screed:</strong> chape, chapes, chapes/uitvullingen.</li>
          <li><strong>Flooring:</strong> vloerwerken, tegelwerken.</li>
          <li><strong>Interior joinery:</strong> binnenschrijnwerk, binnendeuren/uitbekleding, binnendeuren/uitbekledingen, buisbek/zoldluik/platen zold/stijl, karwei binnenschrijnwerk.</li>
          <li><strong>Stairs:</strong> trappen, trap.</li>
          <li><strong>Kitchen:</strong> keuken, keuken (laminaat, kasten).</li>
          <li><strong>Water connection:</strong> aansluiting water, diepsondering, bron en aansluiting.</li>
          <li><strong>Services preparation:</strong> betonplexplaten, uzl, slijpen technieken / boringen, slijpen technieken/boringen.</li>
          <li><strong>Solar:</strong> pv panelen, zonneboiler, zonnepanelen.</li>
          <li><strong>Odd jobs:</strong> karweien, karweiploeg, rest.</li>
        </ul>
        <p>
          Each structural phase&rsquo;s activities are taken as its one step: Preparation (voorbereiding),
          Foundations (funderingen), Shell (ruwbouw), Roof (dakwerken), Exterior joinery (buitenschrijnwerk) and
          Site works (omgevingswerken).
        </p>
        <h2>Appendix B: The projects left out</h2>
        <p>
          DSLIB&rsquo;s other 30 residential building projects, and the first five by code of each other kind of
          construction project, were mapped onto the master afterwards, to see how far the same steps recur. Each
          activity was taken as an existing step, a new step where the work has none, or not placed where its name
          does not say what work it is, every judgement recorded, the master unchanged. The apartment
          building&rsquo;s eight packages, mapped first with 94% to 100% of their activities on an existing step,
          moved into the dataset on that finding.
        </p>
        <Figure table caption="The projects left out, by kind: activities, and the median project's share of activities and of planned cost on an existing step.">
          <table>
            <thead>
              <tr><th>Kind</th><th>Projects</th><th>Activities</th><th>Existing step</th><th>New step</th><th>Not placed</th><th>Median project, activities / cost</th></tr>
            </thead>
            <tbody>
              <tr><td>Residential</td><td>30</td><td>1,345</td><td>82%</td><td>15%</td><td>4%</td><td>78% / 89%</td></tr>
              <tr><td>Commercial</td><td>5</td><td>633</td><td>37%</td><td>15%</td><td>47%</td><td>57% / 78%</td></tr>
              <tr><td>Civil</td><td>5</td><td>152</td><td>26%</td><td>72%</td><td>1%</td><td>21% / 19%</td></tr>
              <tr><td>Industrial</td><td>5</td><td>840</td><td>30%</td><td>62%</td><td>8%</td><td>23% / 15%</td></tr>
              <tr><td>Institutional</td><td>5</td><td>633</td><td>82%</td><td>10%</td><td>8%</td><td>81% / 80%</td></tr>
            </tbody>
          </table>
        </Figure>
        <p>
          The buildings&rsquo; work lands on an existing step, the median residential and institutional project about
          80% of activities and of cost; the civil and industrial projects&rsquo; mostly does not, about 20%, their new
          work their own trades (road works, cable laying, turbine assembly, process plant). Commercial&rsquo;s
          unplaced share is mostly one hotel scheduled room by room.
        </p>
      </>
    ),
};
