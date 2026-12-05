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
      ...built('16', 36),
      ...assigned('No resources recorded.'),
      floors: none('No resources recorded.'),
      forecasting: { status: 'tested', error: 15, over: 0.06, na: ['from'], note: 'Cautious.' },
      descriptors: { status: 'tested', error: 5, over: 0.27, from: 15, ref: 6, note: 'Each step’s planned cost carries the gain.' },
      unimodal: none('Too few records per step.'),
      'descriptors-categorical': none('None recorded.'),
      materials: none('None recorded.'),
      dependent: { status: 'partial', note: 'The cost so far adds little to the cost still to come.' },
      'exposure-level': none('No resources recorded.'),
      pooled: none('No resources recorded.'),
      transfer: none('One kind of project, from one contractor.'),
      contracts: { status: 'tested', note: 'Job totals too narrow, 0.28 over at r = 0.8.' },
      extension: none('Each project’s steps are fixed by its plan before the work.'),
      'extension-effects': none('Each project’s steps are fixed by its plan before the work.'),
      reissue: { status: 'partial', note: 'Re-issued nearer calibration; when steps were known is not recorded.' },
      reforecast: { status: 'tested', error: 5, over: 0.27, ref: 6, na: ['from'], note: 'The cost still to come after one step, against the whole project given the cost so far (0.27 over); after 23, 3% against 36%.' },
      downstream: none('No resources recorded.'),
      'progress-outputs': { status: 'not shown', na: ['error', 'over', 'from', 'ref'], note: 'Which inputs have arrived adds nothing beyond the time elapsed.' },
      'progress-telemetry': none('None recorded.'),
      deviations: { status: 'partial', note: 'Too few projects to separate.' },
      'job-whole': none('No resources recorded.'),
      'context-spread': none('No context recorded.'),
      'context-apart': none('No resources recorded.'),
      'cold-start': { status: 'tested', error: 11, over: 0.26, from: 15, na: ['ref'], note: 'Across the steps, the plan mixed with three projects’ records; without it, the records alone (0.32 over); the plan alone 13% (0.55).' },
      'along-paths': { status: 'tested', error: 7, over: 0.25, from: 44, na: ['ref'], note: 'Duration along the process; without it, the steps’ sum.' },
      'sum-percentiles': { status: 'tested', over: 0.31, na: ['error', 'from', 'ref'], note: 'Accumulated; the steps’ r = 0.8 values summed too cautious (0.06 over, 1.09 times).' },
      correlated: { status: 'tested', error: 4, over: 0.25, from: 5, na: ['ref'], note: 'The project’s cost, steps as running together; without it, as unrelated (0.31 over); a job’s steps 0.23 against 0.28.' },
      selfselect: none('No resources recorded.'),
      thinning: { status: 'tested', error: 6, over: 0.25, from: 6, ref: 10, note: 'Duration, from 10 past projects, forecasting 31 against the reference class forecast’s 20 (0.30 over); without it, from all 15.' },
      selection: { status: 'partial', error: 5, over: 0.27, ref: 6, na: ['from'], note: 'The reference class forecast on the project’s total planned cost; the contractor’s plan closer still.' },
      'metric-kind': none('Both metrics are amounts.'),
      merge: { status: 'tested', error: 6, over: 0.19, from: 6, na: ['ref'], note: 'Paths sampled; without it, the critical path of medians (0.31 over).' },
      interaction: { status: 'not shown', na: ['error', 'over', 'from', 'ref'], note: 'No link between a project’s error and its distinct nodes (0.00).' },
      'next-node': none('Each project’s steps are fixed by its plan before the work.'),
    },
    source: (
      <p>
        DSLIB v3.4 <Cite id="batselier2015" />, a library of real projects&rsquo; schedules, holds 163 construction
        projects, each a workbook of activities with planned and actual durations and costs, tracked over several
        periods. The source was chosen because it is built for project management research, records each
        activity&rsquo;s actual values against its plan, and carries the library&rsquo;s own earned value forecasts
        at each tracking period, against which the model&rsquo;s can be set.
      </p>
    ),
    quality: (
      <ul>
        <li>
          <strong>Rated authentic.</strong> DSLIB&rsquo;s builders rate the plans and progress records of every
          house in the series as authentic.
        </li>
        <li>
          <strong>Durations in slots.</strong> Durations are whole days, 67% on multiples of five, the
          estate&rsquo;s five-day slots, so a duration reads the slot as much as the work.
        </li>
      </ul>
    ),
    preparation: (
      <p>
        Sixteen of the 163 projects were used, the houses one contractor submitted together (C2016-11 to 26), the
        one series among them whose activities repeat across projects: four single houses built whole (C2016-11 to 14), the structural
        work of a fifth (C2016-15), and the finishing of eleven houses on one estate (C2016-16 to 26), 24 activities
        in every estate house. The same contractor&rsquo;s care centre (C2016-27 to 34) was left out, as its
        activities do not repeat. How far the projects left out fit the master is tested in Appendix B. Cost was taken as the metric, as the estate&rsquo;s durations ran to plan in fixed
        five-day slots while every house&rsquo;s costs were tracked and deviate; duration was kept for the order of
        the work. Variations in the activities&rsquo; names across houses were aligned, as listed in Appendix A,
        some by judgement where the names differ, as tiling taken as flooring, and each structural phase&rsquo;s
        activities taken as its one step. Each activity tracked gives one record per metric at its step, its actual
        cost and duration from the last tracking period, the duration its elapsed working days; an activity with no
        actuals gives none: 986 records in all. No resources are recorded: the trades do the work, unnamed.
      </p>
    ),
    gaps: ['G1', 'G3', 'G4', 'G5', 'G6', 'G7', 'G8'],
    wanted: (
      <Figure table caption="Examples of key descriptors (G1) the schedules do not record, each known before a house is built, with the node it would be bound to and the steps it would inform.">
        <table>
          <thead>
            <tr><th>Descriptor</th><th>Kind</th><th>Node</th><th>Steps it would inform</th></tr>
          </thead>
          <tbody>
            <tr><td>Floor area</td><td>numerical</td><td>House</td><td>Screed, Flooring, Plastering, Painting</td></tr>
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
          Utilities), with cost and duration as metrics. Of the 80 arcs, 36 are links the schedules record and 44
          were reasoned. Left out were the recorded links that pass no product, twelve running backwards in the order
          the schedules mostly agree with, mostly where the single houses&rsquo; order differs from the
          estate&rsquo;s, and two that jumped a step within a trade.
        </p>
      ),
      specification: (
        <p>
          The specification was inferred from the activities recorded: the House and its parts, the Structure, the
          Envelope, the Plot, the services (Ventilation, Sanitary and heating, Electrics and Utility connections), the
          Walls and ceilings, the Floors, the Interior joinery, the Kitchen and the Painting, a trade&rsquo;s further
          fixes or surveys each an optional part of its own. Each step&rsquo;s planned cost is bound to the part it
          works on, and the House to its total planned cost. Each project&rsquo;s selection was read back from the
          steps that ran (S2): an estate house derives the finishing, a single house the Structure and the
          finishing, and C2016-15 the Structure alone, 7 distinct selections deriving 7 distinct processes.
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
          In 4 of the 16 projects a step began before one the process puts ahead of it, 19 of 597 pairs, such as Floor
          insulation laid after Screed.
        </p>
      ),
    },
    scoring: (
      <p>
        Each project was forecast from the other fifteen&rsquo;s records, leave-one-out, as all sixteen were built in
        parallel from March 2016. The model is set against the process baseline, the model with neither descriptors nor
        context, each step against the plain median of its past records, and the whole project against the reference
        class forecast on its total planned cost and against the contractor&rsquo;s plan. Cost is the metric scored;
        duration is forecast along the master&rsquo;s paths for the order of the work. The typical error and
        calibration are as the coverage report defines them (its Section 3.4).
      </p>
    ),
    findings: {
      Plan: (
        <p>
          Each job&rsquo;s contract, its steps added as unrelated, gives totals too narrow (0.28 over at{' '}
          <em>r</em> = 0.8), as within a job the steps run over together.
        </p>
      ),
      'Forecasting & risk': (
      <>
        <p>
          The process baseline, each step from its past records with neither descriptors nor context, is cautious
          (15%, 0.06 over at <em>r</em> = 0.8). Each step&rsquo;s planned cost, the one descriptor, takes the
          project to 5%, the reference class forecast on its total planned cost to 6%; the contractor&rsquo;s plan
          itself is closer still for most projects (0.4% to 5%), priced from the bill of quantities and quotes the
          library does not hold. All are low because the projects are alike: one contractor, eleven of them the same
          finishing on one estate, each step priced in a plan itself within 5% for most; with selections and
          descriptors this close, little is left for any forecast to separate. The plan is not closer for the first
          batch, 18% to 19% over plan in every project, which the model corrects to 13% to 15%. With no quantities
          recorded, no unit rate can be learnt, and the plan&rsquo;s price is what scales each step. Where the trace
          is empty, mixing the plan with the first few projects&rsquo; records beats either alone (11% after three
          projects, 0.26 over).
        </p>
        <p>
          The order of the work matters here, as nowhere else in the sources: 94% of projects overlap their steps, and
          duration forecast along the process is 7% against 44% for the steps&rsquo; plain sum. A job&rsquo;s steps
          added as running together come near calibrated (0.23 over at <em>r</em> = 0.8, against 0.28 as
          unrelated). Over the whole
          project, cost accumulated as running together is better calibrated too (0.25 against 0.31), at the same
          error.
        </p>
        <p>
          The model forecasts the projects&rsquo; duration along their paths at 7%. Their calendar runs a quarter
          longer (the paths 0.80 of the span, first start to last end), the sequencing of the jobs on site, which
          passes no product and lies outside the model&rsquo;s scope; against the calendar the model is 21% off and
          short at <em>r</em> = 0.8 in most projects (0.69 over).
        </p>
      </>
      ),
      Control: (
      <>
        <p>
          Re-issuing a job&rsquo;s contract as its steps are reached brings it from 0.89 over at <em>r</em> = 0.8 to
          0.27, though which steps were known from the start is not recorded, so how often a project&rsquo;s
          selection truly grew cannot be read.
        </p>
        <p>
          During progress, the cost still to come is forecast at 3% to 6% from the steps that remain, against a
          reference class forecast given the cost so far that degrades from 6% to 36% as the work goes on. Earned value
          adds to the cost so far the plan&rsquo;s remaining cost, scaled by the project&rsquo;s performance so far,
          where the model adds a forecast of each step still to do, read from the other projects&rsquo; records.
          Against earned value at the same checkpoints, the plan&rsquo;s cost still to do is best early (2% to 4%);
          earned value&rsquo;s performance index then carries early overruns forward and doubles its error mid-way (7%
          to 10%), where the model holds at 4% to 5% and is closer in 9 to 12 of 15 projects. At each project&rsquo;s
          tracking periods, against the earned value forecasts of the final cost recorded with it, the model leads at
          the second (2.4% against 5.4% by the cost performance index, closer in 13 of 16), and the plan (PF = 1) is
          best overall (0.7% to 3.6%). Over all the periods together, where the reference class forecast reaches
          (33 of 52 forecasts), the model&rsquo;s typical error is 2.4% against its 6.3%, closer in 25 against 8,
          though it runs over its forecast at <em>r</em> = 0.8 in 0.30. Sixteen projects of one contractor make the results indicative only.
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
          DSLIB&rsquo;s other residential building projects, and up to five of each other kind of construction
          project, were mapped onto the master afterwards, to see how far the same steps recur. Each activity was
          taken as an existing step, a new step where the work has none, or not placed where its name does not say
          what work it is, every judgement recorded, the master unchanged.
        </p>
        <p className="paper-todo">
          Table: by kind of construction project, the share of activities and of planned cost at an existing step,
          at a new step and not placed; one line on what share of the work lands on an existing step.
        </p>
      </>
    ),
};
