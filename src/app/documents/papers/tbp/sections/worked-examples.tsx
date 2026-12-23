import { Cite, Figure } from '@/components/paper';
import { AttributedStepFigure, CropCycleFigure, FertiliserForecastFigure, PartyPrioritiesFigure, PooledPrioritiesFigure } from '../figures';

/** Table 2: Table 3's columns for the fertilising example. */
const FERTILISE_GAINS = [
  ['Farmer', 'quantity and timing applied, yield, surplus', 'apply the recommended rate', 'the farmer (less spent on fertiliser, cheaper cover and credit), the public'],
  ['Buyer', 'how the grain was grown, its surplus and carbon', 'buy on the record', 'the buyer (a lower price as adoption spreads, assured provenance), the farmer'],
  ['Insurer', "the farm's record against the forecast", 'price cover on it', 'the farmer (a premium on their own record), the insurer (less moral hazard)'],
  ['Public', 'which fields leach', 'set its say and the bound', 'the public (less nitrate, less spent on treatment and repair)'],
];

export function WorkedExamples() {
  return (
    <>
      <h2>Worked example</h2>

      <Figure caption="A crop cycle. A farmer requests a crop of milling wheat from a 40 ha field, and puts cost above yield, left. The need calls for the steps on the right, each level with the node it is mapped from along the dashed line, and arrows pass each step's output to the next. The two steps followed in this section, Fertilise and Harvest Field, are drawn in bold. Numbers are illustrative.">
        <CropCycleFigure />
      </Figure>

      <h3>Fertilise</h3>
      <p>
        <span className="paper-todo">Fertiliser insures the farmer against a poor harvest. Too little nitrogen costs
        yield, while too much costs only the fertiliser, so farmers apply more than the crop is expected to take up.
        What the crop does not take up leaches to rivers and groundwater, and acidifies the soil, at a cost borne by
        others. Each farmer&rsquo;s choice is reasonable, and together they degrade what all depend on, a tragedy of
        the commons.</span> Public money pays farmers to restore soil <Cite id="defra2026sfi" />, while the principle
        that the polluter pays is hardly applied to farming, since diffuse pollution cannot be traced to its source{' '}
        <Cite id="eca2021" />. <span className="paper-todo">The same holds for erosion, compaction and the loss of
        organic matter; nitrate is the case followed here.</span>
      </p>
      <p className="paper-todo">
        Much of the record already exists. Spreaders map what they apply as they work, combines map yield as they
        harvest and soils are tested every few years, but the records stay on the farm, or with the maker of the
        machine, and are not read together.
      </p>
      <p className="paper-todo">
        On the trace they are. Fertilise is mapped from the need, with the rate and timing it specifies, and the
        spreader records the quantity applied beside them (Figure 9). Yield is recorded at Harvest Field. Across the
        fields of the commons, the trace forecasts yield from the quantity applied and the field&rsquo;s descriptors,
        among them the previous crop and the soil (Figure 10). Read forward, it gives the yield to expect at a rate.
        Read back, it gives the least rate at which yield, at a given risk, meets the target. The relationship is
        confounded, as more is applied where yields are poorer, and soil tests and past yields among the descriptors
        reduce it.
      </p>
      <p className="paper-todo">
        What remains is the risk the extra fertiliser was bought against, and an insurer can carry it. It covers
        yield at the target, conditional on the conduct recorded, the quantity and timing applied, and prices the
        cover on the farm&rsquo;s own record. A farmer who takes it has no reason to apply more than the recommended
        rate. No party prescribes the method (Section 4.7), and the farmer chooses whether to take the cover
        (Section 7.3). The insured yield is the standing crop, as losses at harvest fall to the pool of Section 6.2.
      </p>
      <Figure caption="Figure 3 instantiated for fertilising. The node ammonium nitrate, with the rate and timing the need specifies, necessitates the step Fertilise. Its record names the operator, spreader and fertiliser involved, when and in what conditions, and the metrics the spreader records as it works, among them the quantity applied, set beside the rate specified. Its output, the fertilised crop, passes to the steps that follow, and its effect is measured in yield at Harvest Field.">
        <AttributedStepFigure
          node="Ammonium Nitrate"
          step="Fertilise"
          descriptors={['rate (kg N/ha)', 'timing']}
          resources={['operator', 'spreader', 'ammonium nitrate']}
          context={['timestamp', 'field', 'soil moisture']}
          metrics={['quantity applied', 'area covered', 'overlap', 'time taken', 'fuel used']}
          output="Fertilised Crop"
        />
      </Figure>
      <Figure caption="Forecasting yield at Fertilise. Each point is one field, its yield at Harvest Field against the quantity of nitrogen applied, for wheat after wheat and after oilseed rape, each with its own fit. After wheat, the shaded band is the spread at the insured risk level. The recommended rate is the least at which the band&rsquo;s lower edge meets the target yield, below the typical application on the plateau. Values are illustrative.">
        <FertiliserForecastFigure />
      </Figure>
      <p className="paper-todo">
        The farmer weighs mostly cost and yield, and the public mostly the nitrate leached (Figure 11). Leaching is not measured at
        the field but forecast from the surplus, the nitrogen applied less what the grain removes, both on the trace.
        Given an equal say, the many farmers of a catchment would outweigh the one public. The public&rsquo;s say is
        therefore set by its exposure, since the leaching from every field falls on it, here at 0.6 (Figure 12). Who
        sets it is a question of governance (Section 7.3). The cost of removing nitrate from drinking water gives the
        public&rsquo;s weight a price, and once the trace names the field, that cost can fall on its source.
      </p>
      <Figure caption="Figure 6 instantiated for fertilising: the priorities of the farmer and the public over the same metrics. The farmer weighs mostly cost and yield, and the nitrate leached a little, as they bear little of its cost; the public weighs mostly the nitrate leached, and cost and yield through the price and supply of food. Each party&rsquo;s shares sum to one. Values are illustrative.">
        <PartyPrioritiesFigure
          metrics={['cost', 'yield', 'nitrate leached']}
          parties={[
            ['farmer', [0.5, 0.4, 0.1]],
            ['public', [0.1, 0.2, 0.7]],
          ]}
          labelX={80}
        />
      </Figure>
      <Figure caption="The priorities of Figure 11 pooled as in Figure 7, with the public given 0.6 of the say and the farmer 0.4. Each bar shows what each party contributes. Values are illustrative.">
        <PooledPrioritiesFigure
          metrics={['cost', 'yield', 'nitrate leached']}
          parties={[
            ['farmer', [0.5, 0.4, 0.1]],
            ['public', [0.1, 0.2, 0.7]],
          ]}
          say={[0.4, 0.6]}
          labelX={80}
        />
      </Figure>
      <p className="paper-todo">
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

      <h3>Harvest</h3>
      <p className="paper-todo">
        Reducing cost, within a small commons. A farm owns a combine, idle most of the year, or hires or shares one and
        waits its turn in the same weather window. A cooperative shares a combine under a shared risk agreement: its
        pool compensates the member who waits, the loss from the delay read against what the records of the whole
        cycle predict, so it is told apart from the loss from husbandry.
      </p>

      {/* The previous harvest subsection, kept for 6.2 to draw on; delete once 6.2 is written.
      <h3>Harvesting a cereal crop</h3>
      <p>
        The model applies in the same way where production is larger and its capture already instrumented. The option space
        for a cereal crop contains several nodes, from sowing to storage. We follow one of them, the harvested crop,
        whose descriptors are the area of the field and the crop, here wheat or barley. Among the steps it
        necessitates is Harvest Field. The step
        records the time taken, the fuel used and the grain lost behind the combine. Each record names the operator,
        the combine, the contractor and the farm, and the moisture of the standing crop, which the combine measures as
        it works. The quantity and moisture of its output, grain in store, are recorded as metrics, and the grain is
        received as an input by the step that follows, Dry Grain. Combines already
        record area, yield, fuel and position as they work.
      </p>

      <Figure caption="Figure 3 instantiated for a cereal harvest. The node harvested crop, carrying its descriptors, necessitates the step Harvest Field, whose record names the operator, combine and standing crop involved and the metrics recorded, and whose output, grain in store, passes to Dry Grain.">
        <AttributedStepFigure
          node="Harvested Crop"
          step="Harvest Field"
          descriptors={['area', 'crop']}
          resources={['operator', 'combine', 'standing crop']}
          context={['contractor', 'farm']}
          metrics={['time taken', 'fuel used', 'grain lost', 'grain quantity', 'grain moisture']}
          output="Grain in Store"
        />
      </Figure>

      <p>
        Take a contractor whose three operators use two models of combine across 36 fields of between 10 and 60
        hectares, on many farms. Each operator works both models, on both crops, harvested dry, moderate and damp.
        The values are illustrative, within the ranges field studies report for work rates and grain losses. Figures
        9, 10 and 11 read the same records by operator, by combine and by the moisture of the standing crop, a property
        of the material.
      </p>

      <Figure caption="The 36 fields harvested. The harvested crop is stacked by field, each slab's height its area and its shade its crop, dark for wheat and light for barley, with five fields enlarged to its left. Beside it, the time, fuel and grain lost in harvesting are each layered by operator. Each layer is the operator's share of that metric, labelled with how far it lay above or below what the descriptors of their fields would predict.">
        <HarvestByOperatorFigure />
      </Figure>

      <Figure caption="The same fields, with each metric layered by combine. The faster model saves time against its fields, while grain lost, which depends on the operator and the crop, barely differs between combines.">
        <HarvestByCombineFigure />
      </Figure>

      <Figure caption="The same fields, with each metric layered by the moisture of the standing crop. A damp crop takes longer, uses more fuel and loses more grain, whichever operator and combine harvest it.">
        <HarvestByMoistureFigure />
      </Figure>

      <p>
        The operator&rsquo;s effect appears mostly in the grain lost, through ground speed and the setting of the
        header and threshing to the crop, and the combine&rsquo;s in its work rate. The two metrics also trade against
        each other. An operator who drives fast saves time and loses grain, so attribution on one metric alone would
        reward the wrong habit. Because a contractor works across many farms with several machines, operators, combines
        and farms are connected across organisations, not only within one, which is the condition that separates
        their effects. A damp crop slows the combine and raises fuel use and grain lost. It is estimated net of
        operator and combine, so no operator is penalised for the weather. When to harvest is itself a decision,
        recorded as a judgement attributed to whoever made it, so conditioning on moisture at Harvest Field does
        not absorb that choice. Sunshine before harvest dries the crop, and
        so enters the trace through the material it leaves. Moisture also passes downstream. Grain harvested damp takes
        more fuel to dry, so a decision that saves time at harvest can raise cost at Dry Grain, where the grain is
        received as an input and the effect of its moisture is visible to whoever chose when to harvest.
      </p>
      <p>
        A farm choosing a contractor reads the forecast for its fields on both metrics, with their spread, and can
        weigh time against grain lost. An operator who adjusts the threshing to each crop loses less grain than the
        forecast. Recorded as a change to the process, the adjustment is credited to them across the fields of every
        operator who adopts it, diminishing over executions. A manufacturer whose combine loses less at the same work rate sees the same comparison in
        the records for the combine, across every contractor recording against the process.
      </p>
      */}
    </>
  );
}
