import { Cite } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';

export const dslibHousing: Source = {
    name: 'DSLIB housing', slug: 'DSLIB-Housing', doc: 'spd-data-dslib-housing',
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
      forecasting: { status: 'tested', error: 12, over: 0.06, note: 'Cautious.' },
      descriptors: { status: 'tested', error: 5, over: 0.25, note: 'Each activity’s planned cost carries the gain.' },
      unimodal: none('Too few records per step.'),
      'descriptors-categorical': none('None recorded.'),
      materials: none('None recorded.'),
      dependent: { status: 'partial', note: 'The cost so far adds little.' },
      'exposure-level': none('No resources recorded.'),
      pooled: none('No resources recorded.'),
      transfer: { status: 'not yet run', note: 'The single houses from the estate’s finishing.' },
      contracts: { status: 'tested', note: 'Trade totals too narrow, 0.29 over at r = 0.8.' },
      extension: none('Schedules are fixed at the baseline.'),
      'extension-effects': none('Schedules are fixed at the baseline.'),
      reissue: { status: 'partial', note: 'Re-issued nearer calibration; when steps were known is not recorded.' },
      reforecast: { status: 'tested', note: 'Holds as the build goes on.' },
      'earned-value': { status: 'tested', note: 'Level overall; ahead mid-build, 2.8% against 5.4%.' },
      downstream: none('No resources recorded.'),
      'progress-outputs': { status: 'tested', note: 'Which inputs have arrived adds nothing to the time elapsed.' },
      'progress-telemetry': none('None recorded.'),
      deviations: { status: 'partial', note: 'Too few houses to separate.' },
      'job-whole': none('No resources recorded.'),
      'context-spread': none('No context recorded.'),
      'context-apart': none('No resources recorded.'),
      'cold-start': { status: 'tested', note: 'The plan mixed with three houses’ records, 11% and 0.23.' },
      'along-paths': { status: 'tested', note: 'Duration along the process 8% against the sum’s 28%.' },
      'sum-percentiles': { status: 'tested', note: 'Summed percentiles too cautious (0.06 over); accumulated, calibrated.' },
      correlated: { status: 'tested', note: 'A trade’s steps as running together 0.21 over, against 0.29 as unrelated; over the house, cost 0.25 against 0.31.' },
    },
    source: (
      <p>
        DSLIB v3.4 <Cite id="batselier2015" /> holds sixteen houses built by one contractor and submitted together
        (C2016-11 to 26), each a workbook of activities with planned and actual durations and costs, tracked over
        several periods. The source was chosen because the series is the one among DSLIB&rsquo;s construction
        projects whose activities repeat across projects, and because its workbooks carry the library&rsquo;s own
        earned value forecasts at each tracking period, against which the model&rsquo;s can be set.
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
        All sixteen houses of the series were used: four single houses built whole (C2016-11 to 14), the structural
        work of a fifth (C2016-15), and the finishing of eleven houses on one estate (C2016-16 to 26), 24 activities
        in every estate house. The same contractor&rsquo;s care centre (C2016-27 to 34) was left out, as its
        activities do not repeat. Cost was taken as the metric, as the estate&rsquo;s durations ran to plan in fixed
        five-day slots while every house&rsquo;s costs were tracked and deviate; duration was kept for the order of
        the work. Variations in the activities&rsquo; names across houses were aligned, as listed in the Appendix,
        some by judgement where the names differ, as tiling taken as flooring, and each structural phase&rsquo;s
        activities taken as its one step. Each
        activity tracked gives one record per metric at its step, its actual cost and duration from the last
        tracking period, the duration its elapsed working days; an activity with no actuals gives none.
      </p>
    ),
    authoring: (
      <p>
        The master process was taken from the projects&rsquo; schedules (M3, as the coverage report labels it).
        The steps were
        taken as the kinds of activity, 36 in 13 trades&rsquo; jobs. Of the 79 arcs, 24 were
        reasoned: within a trade, each step passes its product to the next in the order the schedules mostly agree
        with, a step a house skips passing it on; between trades, each link the schedules record. Twelve links
        running backwards in that order, mostly where the single houses&rsquo; order differs from the
        estate&rsquo;s, and two that jumped a step within a trade, were left out. In 4 of the 16 houses a step began
        before one the process puts ahead of it, 32 of 727 pairs, each against a link the schedules record, such as
        floor insulation after screed. The specification was built from the
        activities recorded: the house, its structure and its finishing, each step on a node of its own bound to the step&rsquo;s planned
        cost, and the house bound to its total planned cost. Each house&rsquo;s selection was read back from the
        steps that ran (S2): an estate house derives the finishing, a single house
        the structure and the finishing, and C2016-15 the structure alone: 7 distinct processes, and 986 records. No
        resources are recorded: the trades do the work, unnamed.
      </p>
    ),
    scoring: (
      <p>
        Each house was forecast from the other fifteen&rsquo;s records, leave-one-out, as all sixteen were built in
        parallel from March 2016. The model is set against the step baseline, the model with neither descriptors nor
        context, each step against the plain median of its past records, and the whole house against the reference
        class forecast on its total planned cost and against the contractor&rsquo;s plan. Cost is the metric scored;
        duration is forecast along the master&rsquo;s paths for the order of the work. The typical error and
        calibration are as the coverage report defines them (its Section 3.4).
      </p>
    ),
    findings: {
      'Forecasting & risk': (
      <>
        <p>
          The step baseline, each step from its past records with neither descriptors nor context, is cautious (12%, 0.06
          over at <em>r</em> = 0.8). Each activity&rsquo;s planned cost, the one descriptor, takes the house to 5%,
          the whole house on its total planned cost to 6%; the contractor&rsquo;s plan itself is closer still for most
          houses (0.4% to 5%), priced from the bill of quantities and quotes the library does not hold. It is not
          closer for the first batch, 18% to 19% over plan in every house, which the model corrects to 13% to 15%.
          With no quantities recorded, no unit rate can be learnt, and the plan&rsquo;s price is what scales each
          step. Where the trace is empty, mixing the plan with the first few houses&rsquo; records beats either alone
          (11% after three houses, 0.23 over).
        </p>
        <p>
          The order of the work matters here, as nowhere else in the sources: 94% of houses overlap their steps, and
          duration forecast along the process is 8% against 28% for the steps&rsquo; plain sum. Within a trade the
          steps run over together, so a trade&rsquo;s steps added as unrelated give totals too narrow for a contract
          (0.29 over at <em>r</em> = 0.8), and added as running together come near calibrated (0.21). Over the whole
          house, cost accumulated as running together is better calibrated too (0.25 against 0.31), at the same error.
        </p>
      </>
      ),
      Control: (
      <>
        <p>
          Re-issuing a trade&rsquo;s contract as its steps are reached brings it
          from 0.90 over at <em>r</em> = 0.8 to 0.29, though which steps were known from the start is not recorded,
          so how often a house&rsquo;s selection truly grew cannot be read.
        </p>
        <p>
          During progress, the cost still to come is forecast at 4% to 6% from the activities that remain, against a
          whole-house forecast given the cost so far that degrades from 6% to 36% as the build goes on. Earned value
          adds to the cost so far the plan&rsquo;s remaining cost, scaled by the house&rsquo;s performance so far,
          where the model adds a forecast of each activity still to do, read from the other houses&rsquo; records.
          Against earned value at the same checkpoints, the plan&rsquo;s cost still to do is best early (2% to 4%); earned
          value&rsquo;s performance index then carries early overruns forward and doubles its error mid-build (8% to
          10%), where the model holds at 4% to 5% and is closer in 9 to 12 of 15 houses. At the library&rsquo;s own
          tracking periods, against the workbooks&rsquo; forecasts of the final cost, the model leads at the second
          (2.8% against 5.4% by the cost performance index, closer in 11 of 16), and the plan (PF = 1) is best
          overall (0.7% to 3.6%). Sixteen houses of one contractor make the results indicative only.
        </p>
      </>
      ),
    },
    appendix: (
      <>
        <h2>Appendix: Activity synonyms</h2>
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
          Each structural phase&rsquo;s activities are taken as its one step: preparation (voorbereiding),
          foundations (funderingen), shell (ruwbouw), roof (dakwerken), exterior joinery (buitenschrijnwerk) and
          site works (omgevingswerken).
        </p>
      </>
    ),
};
