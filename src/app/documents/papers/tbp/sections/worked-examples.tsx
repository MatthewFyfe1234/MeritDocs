import { Figure } from '@/components/paper';
import { AttributedStepFigure, TeaFigure, HarvestByOperatorFigure, HarvestByCombineFigure, HarvestByMoistureFigure } from '../figures';

export function WorkedExamples() {
  return (
    <>
      <h2>Worked examples</h2>

      <h3>Making tea</h3>
      <p>
        A specification for tea has nodes such as hot water and tea, and optionally milk and/or sugar, and its steps include
        Fill and Boil Kettle, Brew and Pour. We follow one node, hot water, whose descriptors are the number of cups (which sets the
        volume required) and the target temperature. Among the steps it necessitates is Fill and Boil Kettle, whose metrics are the time taken, the
        energy used and the water drawn, and the volume and temperature of its output, which Brew receives as an
        input. Each record names the worker and the kettle, the material is water, and each record is timestamped.
      </p>

      <Figure caption="Figure 2 instantiated for tea. The node hot water, carrying its descriptors, necessitates the step Fill and Boil Kettle, whose record names the worker, kettle and water involved and the metrics recorded, and whose output, hot water, passes to Brew.">
        <AttributedStepFigure
          node="Hot Water"
          step="Fill and Boil Kettle"
          descriptors={['number of cups', 'target temperature']}
          resources={['worker', 'kettle', 'water']}
          context={['timestamp']}
          metrics={['time taken', 'energy used', 'water drawn', 'volume delivered', 'temperature reached']}
          output="Hot Water"
        />
      </Figure>

      <p>
        Take an office kitchen with two workers and two kettles, one of 3 kW and one of 2 kW. Each worker makes four
        rounds, two with each kettle, and the rounds vary in the number of cups and the target temperature. Figure 5
        shows the eight rounds and the time, energy and water drawn in them, by worker and by kettle. The same
        records can be read by any component of the trace, each net of the others and of what the descriptors
        demanded. The values are illustrative, and the figures show the form of the output, not that the estimator
        recovers true effects.
      </p>

      <Figure caption="Eight rounds of tea. Hot water is stacked by round, each slab's height its number of cups and its shade its target temperature. Beside it, the time, energy and water drawn in Fill and Boil Kettle are each layered by worker, above, and by kettle, below. Each layer is that group's share of the metric, labelled with how far it lay above or below what the descriptors of its rounds would predict. The faster kettle saves time against its rounds, while water drawn, which depends on the worker, does not differ between kettles.">
        <TeaFigure />
      </Figure>
      <p>
        The worker&rsquo;s effect appears mostly in the water drawn. An overfill wastes water, energy and time, and an
        underfill shows as a shortfall in the volume delivered and calls for a second boil, recorded against the
        same round. The kettle&rsquo;s effect appears in the rate at which it heats a given
        volume. Because time is roughly the volume drawn multiplied by the kettle&rsquo;s time per litre, the effects multiply,
        and the decomposition applies to the logarithms of the metrics. A shared kitchen, where staff use whichever
        kettle is free, connects every worker with every kettle, so both effects can be separated. Where each person
        keeps their own kettle, the two cannot be told apart. Once the kettles&rsquo; effects are well
        estimated, a new member of staff is placed within a few rounds. Tap water is colder in winter, so the same
        round takes longer and uses more energy in January. Read by month, from the timestamp, the season is estimated net of worker and
        kettle, so no worker is penalised for it.
      </p>
      <p>
        Water that cools between the two steps reaches Brew below the target temperature, and the tea is weaker. The
        interval between the two records attributes the loss to the delay, not to the boil.
      </p>
      <p>
        The forecast for a given number of cups is a distribution of time, energy and water. A client wanting tea for
        10 can read which workers and kettles deliver 10 cups closest to the volume required, and with the least
        spread. A worker who reliably draws close to that volume is credited with the water, energy and time they save,
        whether they are paid by the hour or by output.
      </p>
      <p>
        A worker who starts filling by the cup markings draws less water, and their rounds come in better than the
        forecast. Recorded as a change to the process, filling by the markings is identified in the rounds of every
        worker who adopts it, and its originator is credited with the water, energy and time it saves across those
        rounds, diminishing over executions, while the forecast tightens to the new level. A kettle maker whose
        model heats faster sees the same comparison in the records for the kettle. The same record would let the maker be
        paid for the hot water its kettles deliver, by the energy and time they save against the forecast, rather than
        for the kettles it sells.
      </p>

      <h3>Harvesting a cereal crop</h3>
      <p>
        The same applies where production is larger and its capture already instrumented. A specification
        for a cereal crop contains several nodes, from sowing to storage. We follow one of them, the harvested crop,
        whose descriptors are the area of the field and the crop, here wheat or barley. Among the steps it
        necessitates is Harvest Field. The step
        records the time taken, the fuel used and the grain lost behind the combine. Each record names the operator,
        the combine, the contractor and the farm, and the moisture of the standing crop, which the combine measures as
        it works. The quantity and moisture of its output, grain in store, are recorded as metrics, and the grain is
        received as an input by the step that follows, Dry Grain. Combines already
        record area, yield, fuel and position as they work.
      </p>

      <Figure caption="Figure 2 instantiated for a cereal harvest. The node harvested crop, carrying its descriptors, necessitates the step Harvest Field, whose record names the operator, combine and standing crop involved and the metrics recorded, and whose output, grain in store, passes to Dry Grain.">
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
        7, 8 and 9 read the same records by operator, by combine and by the moisture of the standing crop, a property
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
    </>
  );
}
