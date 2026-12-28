import { Cite, Figure } from '@/components/paper';
import {
  AttributedStepFigure, CropCycleFigure, FertiliserForecastFigure, PatientCareFigure, UnitAttributionFigure,
} from '../figures';

/** Table 2: Table 3's columns for the fertilising example. */
const FERTILISE_GAINS = [
  ['Farmer', 'quantity and timing applied, yield', 'apply the specified rate', 'the farmer (less spent on fertiliser, cover against a poor yield and weather), the public'],
  ['Buyer', 'how the grain was grown', 'buy on the record', 'the buyer (assured provenance), the farmer (a premium for it)'],
  ['Insurer', "the farm's record against the forecast", 'price cover on it', 'the farmer (a premium on their own record), the insurer (less moral hazard and adverse selection)'],
  ['Public', 'which fields leach', 'set its say', 'the public (less nitrate in water, less spent removing it)'],
];

export function WorkedExamples() {
  return (
    <>
      <h2>Worked examples</h2>
      <p className="paper-todo">
        Two examples are given to show the model&rsquo;s range. The first, from farming, follows a cost borne by the
        public that cannot be traced to its source. The second, from healthcare, follows work whose value shows only
        later, in the care of others. Both are hypothetical, with illustrative numbers.
      </p>

      <h3>Fertilise</h3>
      <p>
        Agriculture is the largest pressure on Europe&rsquo;s rivers, lakes and groundwater{' '}
        <Cite id="eea2024water" />. About 60% of the nitrogen added to cropland, most of it as fertiliser, is lost to the environment{' '}
        <Cite id="zhang2015" />, and 14.1% of the EU&rsquo;s groundwater monitoring stations held more nitrate
        than the 50 mg/l allowed in drinking water in 2016&ndash;2019 <Cite id="eea2025nitrate" />. Public money pays to
        repair the damage, while measures to prevent it achieve little, since diffuse pollution cannot be traced to
        its source <Cite id="eca2021" />.
      </p>
      <p>
        Nitrogen raises yield up to a point that varies with the field and the season.
        Too little costs yield, while too much costs only the fertiliser, so farmers apply more than the crop is
        expected to take up, insuring against a shortfall themselves, since cover would be costly when insurers
        know less than the farmer about the field and how it is farmed <Cite id="just1999" />. What the crop does not take
        up leaches to rivers and groundwater, and acidifies the soil, at a cost borne by others. Each farmer&rsquo;s
        choice is reasonable, and together they degrade what all depend on.
      </p>
      <p>
        Here we show how TBP, within a process commons, can provide a basis for industry-wide optimisation of the
        process and for insurance against a yield that falls short, and the insurance in turn regulates the quantity
        of fertiliser used (Figure 10). The approach leans on telemetry already available in farm machinery.
        Spreaders map what they apply as they work and combines map yield as they harvest, but the records stay on
        the farm, or with the maker of the machine, and are not read together.
      </p>
      <Figure caption="A crop cycle, in the form of Figure 3: the request for a crop of milling wheat, with its need and priorities (left), and the steps the need calls for (right). Fertilise, the step followed, shown in bold. Values are illustrative.">
        <CropCycleFigure />
      </Figure>
      <p>
        The case is made mainly at Fertilise, the only step the fertiliser node necessitates (Figure 11). The choice at its
        heart is the least rate of nitrogen that secures the target yield.
      </p>
      <Figure caption="Figure 4 instantiated for fertilising: the node fertiliser, with the rate and timing the need specifies, and the step Fertilise, among whose metrics the spreader records the quantity applied. Its effect is measured in yield at Harvest Field.">
        <AttributedStepFigure
          node="Fertiliser"
          step="Fertilise"
          descriptors={['rate (kg N/ha)', 'timing']}
          resources={['operator', 'spreader', 'ammonium nitrate']}
          context={['timestamp', 'field', 'soil moisture']}
          metrics={['quantity applied', 'area covered', 'overlap', 'time taken', 'fuel used']}
          output="Fertilised Crop"
        />
      </Figure>
      <p>
        The spreader records the quantity applied beside the rate specified, and yield is recorded at the Harvest Field
        step. Across the commons, the trace forecasts yield from the quantity applied and the descriptors of many
        fields, such as their previous crop and soil type (Figure 12). This gives the least rate at which yield,
        at a given risk, meets a target.
      </p>
      <Figure caption="Forecasting yield at Fertilise. Each point is one field, its yield at Harvest Field against the quantity of nitrogen applied, for wheat after wheat and after oilseed rape, each with its own fit. After wheat, the shaded band is the spread at the insured risk level. The specified rate is the least at which the band&rsquo;s lower edge meets the target yield, below the typical application on the plateau. Values are illustrative.">
        <FertiliserForecastFigure />
      </Figure>
      <p>
        The farmer prioritises mostly cost and yield, and the public mostly the nitrate leached (Section 4.6).
        The public&rsquo;s say against each farmer is set by its exposure, since the leaching from every field falls
        on it. Who
        sets it is a question of governance (Section 7.3). Resolved, the priorities set the target yield and the
        risk at which the forecast is read, and so the specified rate, which falls as the public&rsquo;s say grows.
      </p>
      <p>
        What remains is the risk the extra fertiliser was bought against, which an insurer can carry, together with
        the risk of damage from weather, on condition that telemetry shows the process was followed at the
        specified rate and timing. The cover is for yield at the target, priced on the farm&rsquo;s own record. A
        farmer who takes it has no reason to apply more than the specified rate.
      </p>
      <p>
        Each party gains from what the trace records of the others (Table 2). The private gains draw farmers in, and
        the public gain follows without any farmer acting against their interest.
      </p>
      <Figure table caption={<>Table 3 instantiated for fertilising: what is read of each party, and who gains from it.</>}>
        <table>
          <thead>
            <tr>{['Party read', 'The record shows', 'So it pays them to', 'Who gains'].map((h) => <th key={h} style={{ textAlign: 'left' }}>{h}</th>)}</tr>
          </thead>
          <tbody>
            {FERTILISE_GAINS.map((row) => (
              <tr key={row[0]}>
                {row.map((cell, i) => <td key={i} style={{ textAlign: 'left', verticalAlign: 'top' }}>{cell}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </Figure>

      <h3>Give Drugs</h3>
      <p>
        Around one in 20 patients is harmed by care in ways that could have been prevented{' '}
        <Cite id="panagioti2019" />, and 4.3 million patients a year acquire an infection while in hospital in the EU
        and EEA <Cite id="ecdc2024hai" />. Treating such harm takes about 15% of hospital
        spending and activity in OECD countries <Cite id="slawomirski2017" />. The harm often appears days later,
        under a different team, so it is not easily traced to the care it followed.
      </p>
      <p>
        Take a patient in hospital with suspected sepsis. Before tests can show the cause, guidelines advise broad
        cover, often vancomycin with piperacillin&ndash;tazobactam. A day or two later the results often show whether
        that cover is still needed. Where it is not, narrowing to one drug spares the patient the combination&rsquo;s
        higher risk of kidney injury <Cite id="luther2018" />, which is linked to longer stays and a
        higher risk of death <Cite id="chertow2005" />. Yet prescribers are often unwilling to stop a treatment that
        seems to be working <Cite id="krockow2019" />. Stopping carries a risk that would be immediate and theirs,
        while the injury comes later, often under another team. Each choice is reasonable, but keeping the broad
        cover adds more harm in aggregate.
      </p>
      <p className="paper-todo">
        Here we show how TBP, within a process commons, can forecast the outcomes of each option when the culture
        result returns, and attribute the later injury to the drugs given, so that the choice at the bedside is made
        against what has followed such choices before (Figure 13). The approach leans on records hospitals already
        keep. Each dose is recorded as it is given and creatinine is measured through the stay, but the records stay
        with each hospital and are not read together.
      </p>
      <Figure caption="A course of care, in the form of Figure 3, truncated to the branch followed: the request for the patient&rsquo;s care, with its need (left), and the steps the need calls for (right). The drugs start at once, while the cultures are taken and tested. The result, the organism or none found, updates the patient&rsquo;s state, and the doses that follow are given against it. Give Drugs, the step followed, shown in bold. Steps are named for what the example follows; in practice several fall within broader steps.">
        <PatientCareFigure />
      </Figure>
      <p className="paper-todo">
        The case is made at Give Drugs (Figure 14). Each dose leaves a record, and once the cultures return, their
        result is context in the records that follow. Kidney injury is recorded later, at Monitor Creatinine, and the
        trace reads it back against the doses before it, including those given before the patient changed hands. The
        evidence accrues from daily care rather than from separate studies.
      </p>
      <Figure caption="Figure 4 instantiated for giving drugs: the node infection, with its suspected source and severity, and the step Give Drugs, each execution of which gives one dose: the drug chosen, the amount given and the time taken to infuse it. Kidney injury, length of stay and death or readmission are metrics of its output, recorded days later, often under another team.">
        <AttributedStepFigure
          node="Infection"
          step="Give Drugs"
          descriptors={['suspected source', 'severity']}
          resources={['prescriber', 'unit', 'drug']}
          context={['timestamp', 'culture result', 'creatinine at the time']}
          metrics={['amount given', 'infusion time']}
          output="Treated Patient"
          outputMetrics={['kidney injury', 'length of stay', 'death or readmission']}
        />
      </Figure>
      <p className="paper-todo">
        When the result returns, the trace forecasts kidney injury and relapse under each option for like cases.
        The choice is least certain where no organism is found, and there the forecast matters most. It gives the
        least cover that secures recovery at a given risk, as at Fertilise it gives the least rate that secures the
        target yield.
      </p>
      <p className="paper-todo">
        A prescriber who follows the forecast is covered, since a relapse is read against the forecast rather than
        as their error. A departure is recorded too, and one that does better is evidence of something the forecast
        lacked, and is credited.
      </p>
      <p className="paper-todo">
        Each prescriber&rsquo;s and unit&rsquo;s outcomes are read against what was forecast for their cases, so an
        injury that appears later, under another team, still returns to their record. A single injury is not pinned
        on one choice. What the record shows is a pattern, outcomes above or below the forecast across like cases. A
        rise in creatinine is also context for the next dose, so it informs the drugs still being given.
      </p>
      <p className="paper-todo">
        Across units, attribution separates a unit&rsquo;s effect from the difficulty of its cases (Figure 15). Who
        receives which drug, and in which unit, is not random, so these effects are associations, a limit taken up in
        the boundary conditions.
      </p>
      <Figure caption="Attribution at Give Drugs, in the form of Figure 6. Each point is one unit&rsquo;s patients in one band of case difficulty, read as the risk of kidney injury forecast from the case alone. Solid line the forecast; dashed lines the forecast scaled by each unit&rsquo;s effect, the ratio of its injuries to those forecast for its cases. Values are illustrative.">
        <UnitAttributionFigure />
      </Figure>
      <p className="paper-todo">
        The patient gains from less injury and shorter stays, the prescriber from a choice they can defend, and the
        hospital or payer from the cost of the stays saved. The evidence itself is a public gain, and better practice
        spreads across the commons without waiting for trials.
      </p>
    </>
  );
}
