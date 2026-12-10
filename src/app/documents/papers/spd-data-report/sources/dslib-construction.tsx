import { Cite, Figure } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';
import processImage from '../sourceimages/dslib-construction-process.png';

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
      forecasting: { status: 'tested', error: 62, over: 0.29, note: 'Far off, as without the planned cost a step has no indication of how much work it covers.' },
      descriptors: { status: 'tested', error: 5, over: 0.38, note: 'Each step’s planned cost carries the gain, against the baseline’s 62%; the forecasts too narrow.' },
      unimodal: none('Too few records per step.'),
      'descriptors-categorical': none('None recorded.'),
      materials: none('None recorded.'),
      dependent: { status: 'not shown', error: 4, na: ['over'], note: 'The cost still to come after five steps, given the cost so far; without it, the steps alone, 4%. The cost so far adds nothing.' },
      'exposure-level': none('No resources recorded.'),
      pooled: none('No resources recorded.'),
      transfer: { status: 'not shown', error: 2, over: 0.50, note: 'The apartment building’s packages forecast from the houses’ shared steps, on the 2 every arm forecast, too few to tell (from their own records alone, 32%); the houses lose nothing by the packages beside them (7% against 6%).' },
      contracts: { status: 'tested', note: 'Job totals too narrow, 0.28 over at r = 0.8 on 123 jobs; as running over together, 0.20.' },
      extension: none('Each project’s steps are fixed by its plan before the work.'),
      'extension-effects': none('Each project’s steps are fixed by its plan before the work.'),
      reissue: none('Each project’s steps are fixed by its plan before the work, and none of the 155 jobs extends beyond it.'),
      reforecast: { status: 'tested', error: 5, na: ['over'], note: 'The cost still to come after one step, against the whole project given the cost so far; after 23, 3% against 36%. The final duration with the dated plan, against earned schedule, closer in 20 of 24 projects at the first tracking period, with hindsight of the other projects.' },
      downstream: none('No resources recorded.'),
      'progress-outputs': { status: 'not shown', na: ['error', 'over'], note: 'Which inputs have arrived adds nothing beyond the time elapsed.' },
      'progress-telemetry': none('None recorded.'),
      deviations: { status: 'not shown', note: 'At half-way, neither flag followed by an overrun much above the 27% base (29% single, 33% summed).' },
      'job-whole': none('No resources recorded.'),
      'context-spread': none('No context recorded.'),
      'context-apart': none('No resources recorded.'),
      'cold-start': { status: 'partial', error: 11, over: 0.27, note: 'Across the steps, the plan mixed with five projects’ records; without it, the records alone, 15% (0.35 over); the plan alone 11% (0.57). The mix gains calibration, not accuracy.' },
      'along-paths': { status: 'tested', error: 8, over: 0.12, note: 'Duration along the process; without it, the steps’ sum, 35% (0.04 over).' },
      'sum-percentiles': { status: 'tested', over: 0.25, na: ['error'], note: 'Accumulated; the steps’ r = 0.8 values summed too cautious (0.04 over, 1.09 times).' },
      correlated: { status: 'not shown', error: 5, over: 0.36, note: 'The project’s cost, at the fitted correlation, which is zero, so as if unrelated (0.36 over); 0.14 only if the steps are assumed fully dependent.' },
      selfselect: none('No resources recorded.'),
      thinning: { status: 'partial', error: 8, over: 0.14, note: 'Duration, from 10 other projects, forecasting 45 of 48 against the reference class forecast’s 22, figures on the 22 both forecast: the reference class closer but 0.32 over; from all 23, 7%, the reference class forecast 2%.' },
      selection: { status: 'partial', error: 4, over: 0.33, note: 'Against the reference class forecast on the project’s total planned cost: 12% against 4%, on the 15 both forecast; the contractor’s plan, scaled by the other projects’ overrun, closer still (2%, on 19 of 24).' },
      'metric-duration': { status: 'tested', error: 7, over: 0.20, note: 'Duration, with each step’s planned cost, against the baseline’s 30% (0.29 over).' },
      merge: { status: 'partial', error: 7, over: 0.14, note: 'The 221 converging steps, paths sampled; without it, the critical path of medians, as close (7%) but later than its forecast in 0.41.' },
      interaction: { status: 'not shown', na: ['error', 'over'], note: 'No link between a project’s error and its distinct nodes (+0.05).' },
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
          <strong>Durations in slots.</strong> Durations are given in whole days. Of the data which was
          used, 62% was given in multiples of five days.
        </li>
      </ul>
    ),
    preparation: (
      <p>
        Of the 163 projects, 24 were used (C2016-11 to 34), all from one contractor,
        whose activities repeat across projects: four single houses built whole (C2016-11 to 14), the structural work
        of a fifth (C2016-15), the finishing of 11 houses on one estate (C2016-16 to 26), 24 activities in every
        estate house, and the eight work packages of an apartment building (C2016-27 to 34), four structural and four
        finishing. How far the projects left out fit the master is shown in Appendix C. Cost was used as the primary metric,
        as the estate&rsquo;s durations ran to plan in fixed five-day slots while every project&rsquo;s costs were
        tracked and deviate; duration was used for the order of the work. Variations in the activities&rsquo; names
        across projects were aligned, as listed in Appendix B, some by judgement where the names differ, and each structural phase&rsquo;s activities taken as its one step. Each activity tracked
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
          The source records no specification, so one was inferred from what the recorded activities work on: a
          root node for the building, named Building, with its parts, the Structure,
          the Envelope, the Plot, the services (Ventilation, Sanitary and heating, Electrics and Utility connections),
          the Walls and ceilings, the Floors, the Interior joinery, the Kitchen and the Painting, a trade&rsquo;s
          further fixes or surveys each an optional part of its own. Each step&rsquo;s planned cost is bound to the
          part it works on, and the Building to its total planned cost. Each project&rsquo;s selection was read back
          from the steps that ran (S1): an estate house derives the finishing, a single house the Structure and the
          finishing, C2016-15 the Structure alone, and each apartment package the Structure or the finishing it
          carries, 13 distinct selections in all.
        </p>
      ),
      choices: (
        <p>
          Within a job, the steps follow the order the schedules mostly agree with. Between jobs, a link was kept
          where the later step works on, or needs, the earlier one&rsquo;s product, as the Plastering step covers the
          Wiring product; a link that only sequences the work on site, as the Electrics, finishing step before Site
          works, passes no product and
          was left out.
        </p>
      ),
      records: (
        <p>
          A step began before one the process puts ahead of it in 21 of the 650 ordered step pairs across the projects, such as the plumbing&rsquo;s finish begun before the electrics&rsquo; (4 of 15); none
          against the reasoned arcs.
        </p>
      ),
    },
    metric: 'Cost',
    scoring: (
      <p>
        Each project was forecast from the records of the other 23 (leave-one-out), as all 24 were
        built in parallel from March 2016. The reference class forecast matches on the total planned cost, and the
        whole project is also set against the contractor&rsquo;s plan. Duration is forecast along the
        master&rsquo;s paths for the order of the work.
      </p>
    ),
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, its steps added as unrelated, gives totals too narrow, as within a job the
          steps run over together; added as running together, they are calibrated.
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The process baseline is far off, as without the planned cost a step has no indication of how much work it covers,
          which differs widely between a house and the apartment building. Each step&rsquo;s planned cost, used as a descriptor, brings the houses and the apartment building alike close,
          but its range is too narrow, even at <em>r</em> = 0.9 (8 of 24 over). The reference class forecast on the
          total planned cost falls well behind the model. The
          contractor&rsquo;s plan, scaled by the other projects&rsquo; median overrun, is closer still, priced from
          the bill of quantities and quotes the library does not hold.
          All are low: the projects share one contractor, 11 of them are the same finishing on one estate, and
          most were priced in a plan within 5% of their actual cost (18 of 24). The plan is not closer for the first three
          estate houses, each 18% to 19% over plan, which the model corrects. With no quantities recorded, no unit rate
          can be learnt, and the plan&rsquo;s price is what scales each step.
        </p>
        <p>
          Whether the apartment building&rsquo;s packages gain from the houses&rsquo; shared steps cannot be told from the 2 every arm
          forecast; the houses lose nothing by the packages beside them. No resources are recorded, so no test of
          the agent can be made.
        </p>
        <p>
          Over the whole project, the steps&rsquo; costs show no fitted correlation; assumed fully dependent, they
          are better calibrated, at the same error. Where several paths meet, sampling each path is as close as the
          critical path of medians and better calibrated.
        </p>
        <p>
          Where the trace is thin, the steps still forecast nearly every project, the reference class forecast under
          half. Mixed with the plan, the first few projects&rsquo; records gain calibration but not accuracy.
        </p>
        <p>
          The model forecasts the projects&rsquo; duration closely, along their paths, ahead of the reference class
          forecast (14%). Their calendar runs longer (the paths 0.92 of the span, first start to last end), the
          apartment building&rsquo;s packages leaving time between their activities, blocks and floors waiting on
          each other, which passes no product and lies outside the model&rsquo;s scope; against the calendar the
          model is 25% off, and the actual runs over its forecast at <em>r</em> = 0.8 in 0.46 of projects.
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
          During progress, the cost still to come is forecast closely from the steps that remain, where a
          reference class forecast given the cost so far degrades as the work goes on. Earned
          value adds to the cost so far the plan&rsquo;s remaining cost, scaled by the project&rsquo;s performance so
          far, where the model adds a forecast of each step still to do, read from the other projects&rsquo; records.
          Against earned value at the same checkpoints, the plan&rsquo;s cost still to do is best early (2% to 4%);
          earned value&rsquo;s performance index then carries early overruns forward and doubles its error mid-way (7%
          to 10%), where the model holds at 3% to 6%. At each project&rsquo;s tracking periods, against the earned
          value forecasts of the final cost recorded with it, the model leads at the second (1.7% against 4.0% by the
          cost performance index, closer in 16 of 24) and is level at the first and third, and the plan (PF = 1) is
          close throughout (0.0% to 3.0%). Over all the periods together, where the reference class forecast reaches
          (45 of 75 forecasts), the model&rsquo;s typical error is 1.7% against its 12.3%, closer in 37 against 8,
          though it runs over its forecast at <em>r</em> = 0.8 in 0.40. With 24 projects of one contractor, the
          results are indicative only.
        </p>
        <p>
          The final duration was set against earned schedule at the same periods. Without the plan, earned schedule
          leads throughout, within about 1% against the model&rsquo;s 13% at the first. Given the dated plan it
          extends, the remaining planned days scaled by each step&rsquo;s ratio of actual to planned duration, read
          from the other projects, the model is closer on most projects, 21 of 23 at the third period (0.7% against 1.1% at the second, 0.4% against 1.1% at the third), and 0.21 to 0.35 over at{' '}
          <em>r</em> = 0.8, where earned schedule&rsquo;s single date is overrun in nearly every project. At the
          fourth, on 4 projects, earned schedule leads (0.3% against 1.2%). Most of the gain is scaling the
          plan by the other projects&rsquo; overrun: one ratio pooled over every step is as close (0.2% to 0.3%),
          but too narrow (0.46 over), so the steps add calibration rather than accuracy.
        </p>
      </>
      ),
    },
    appendix: (
      <>
        <h2>Appendix A: The master process</h2>
        <Figure caption="The master process: each step in its job's lane, the products passed between steps named on the arcs; solid arcs within a job, dashed between jobs, recorded in colour, reasoned in grey.">
          <img src={processImage} alt="DSLIB construction's master process" style={{ width: '100%', height: 'auto' }} />
        </Figure>
        <h2>Appendix B: Activity synonyms</h2>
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
        <h2>Appendix C: The projects left out</h2>
        <p>
          DSLIB&rsquo;s other 30 residential building projects, and the first five by code of each other kind of
          construction project, were mapped onto the master, to see how far the same steps recur. Each
          activity was taken as an existing step, a new step where the work has none, or not placed where its name
          does not say what work it is, every judgement recorded, the master unchanged.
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
