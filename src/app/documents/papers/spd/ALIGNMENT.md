# Alignment with SNN and TBP

Where SNN or TBP has moved away from SPD's current text, for consideration when SPD is next revised. Delete a point once it is settled.

## From SNN

- **Selection is now Need**: what a project is to deliver. It reads more plainly and frees "selection" for choosing agents and methods.
- **Option space and process space** (on trial in SNN and TBP): these replace master specification and master process. A specification usually describes one job, while this is everything that could be delivered. The names pair up: a need is a choice within the option space, and the project process is the part of the process space it calls for.
- **Open options**: a need may leave an option open, such as buttercream or fondant on a cake, and the derivation then includes the steps of each alternative. In SPD the selection settles every option.
- **Priorities**: the share of importance given to each metric, set with the need to make a query (TBP has them too). They weigh the forecasts against each other, and so bear on the choice of process, tools, materials, agents and so on. For agents they may rank who has first refusal, or narrow who is eligible. SPD has no priorities: it forecasts each metric separately, and eligibility rests on qualifications and the record alone. How priorities act on each choice is not yet settled (SNN NOTES, Open questions).
- **Risk level**: SNN sets the level a forecast is read at as part of the priorities, with the middle value used if nobody sets it. SPD has the level but, without priorities, it stands alone.
- **Properties of products received**: in SNN these are inputs to the receiving step's fit, with weights of their own, so one step's work shows in the next one's forecast. SPD allows earlier steps' records only as context.
- **Drawing**: SNN draws steps as circles and marks open options in outline. SPD draws steps as boxes and has nothing for an open option.
- **Tool and material** (TBP too): a tool is what a step uses without consuming it, a material what it consumes. SPD splits on embodiment instead, so a consumable such as sandpaper or a face mask is a tool there and a material here.
- **Context** (TBP too): align SPD's definition with SNN's and TBP's.

- **Comparison table** (TBP too, see CONVENTIONS.md, Comparison tables): add the family rule to the caption ("or a family where only some members have it"); rename "Eligibility from trace" to "Eligibility by criteria" and "Self-selected by agents" to "Work self-selected", the names SNN and TBP use; move the gloss on typed products from the caption to a definition below the table.
- **Related work subsections** (possible): SNN's two subsections follow its title's two words, neural networks (opened by the general framework of parallel distributed processing) and stigmergy (opened by Heylighen), each with its own table. SPD's title splits the same way: project delivery (its table's planning and control, and process structure groups, with an anchor such as the critical path method) and stigmergy (trace and coordination, already opened by Heylighen). Each section can run to several paragraphs.

- **Kinds and finiteness** (the preamble to Definitions): "recorded data, a project's own" does not fit the trace or context, which span all projects; SNN reads "written as projects are executed". The finiteness sentence names the specification, the process, the selection and the agents but not tools, materials, metrics or descriptors' categories; SNN reads "the given objects and the need are taken finite". The Kind badge is now a shared component (papers/components/kind.tsx).

### Definitions SNN uses that SPD lacks

SNN's glosses in neural-network terms (input space, architecture, training example and so on) are intended differences, not listed here.

- **Query**: a need plus priorities, answered with the forecasts, the project process and the agents assigned. SPD has no term for what a project asks of the model. TBP calls it a request; one name is needed.
- **Record**: SNN defines it on its own, one execution of a step with its context and metrics, and the trace as all records. SPD defines a record only within the trace, and each holds one metric, so one execution is several records.
- **Context, primary and secondary** (TBP too, refines the Context point above): primary context is what a record names, secondary any data associated with it, on the trace or held elsewhere, such as a supplier, a version of an autonomous agent or the weather. SPD's context is what the trace records, with attributes of what a record names, so data held off the trace has no place.
- **Fit**: a step's learned function, from descriptors, context and properties of products received to a metric. SPD uses fit(R) within the forecast and discusses the fit under applying the model, but does not define it.
- **Weight** (TBP too): a descriptor's effect on a metric at a step, or a received product's property's, learned from the trace. SPD writes θ(D) for the descriptors' effect without defining it as a term.
- **Innovation** (TBP too, defined differently): a new option, such as a variant of a step, a tool, a material or a newly acquired skill, kept where its recorded effect net of the trace improves a metric against its forecast. SPD has no innovation.
- **Agent** (TBP too): any qualified entity that can select itself, including an autonomous system. SPD's agent is a person or a crew, and self-selection is not part of the definition.

## From TBP

- **A need across the lifecycle**: one need serves a product's whole life, delivery closing the deviation from nothing and maintenance the deviations that arise later, so routine and remedial processes record against the same need. SPD's Limitations lists a specification shared across processes as not yet modelled.
- **Valueflows** (an entry remains in TBP's references.json, though TBP no longer cites it): an extension of the resource–event–agent model of accounting (McCarthy 1982) with recipes, which link the specification of an output to the processes and inputs that produce it. That is close to SPD's derivation of process from specification, and SPD does not cite it. Consider it for Related work (Deriving process structure from product structure) and a row of Table 1.

### Definitions TBP uses that SPD lacks

Query, record, secondary context, weight and agent are under SNN above.

- **Step by output**: a step is defined by its output rather than its method. SPD defines it as the smallest unit the model forecasts, with the tool functions it requires.
- **Descriptors scale or select**: in the definition, numerical descriptors scale the metrics' distribution and categorical ones select among distributions without changing the steps. SPD says this in the forecast, not the descriptor.
- **Output**: the state of the product a step delivers, its measures being metrics, received as an input by the steps that follow. SPD's product covers it; one name is needed.
- **Resource**: an agent, tool or material, each carrying metrics of its own, such as an agent's hours, which reconciliation checks the trace against. SPD has no common term and records metrics only at steps and products.
- **Record contents**: TBP's record adds location ℓ and the descriptor values D, links an input to the record of the step that made it, holds events within an execution where capture is instrumented, and records judgements (certifying a worker, overriding a forecast, revising a mapping) as attributable events. SPD's record has none of these.
- **Effects of resources**: the deviation of an execution from its forecast decomposes into agent, tool, material and context effects, estimated jointly so each is read net of the others. SPD conditions a forecast on a context but does not separate resources' effects.
- **Score**: a combination of items from an agent's records at a step, with explicit priorities; the one used for eligibility is held in the commons, and each party may apply its own. SPD sets eligibility by criteria with floors and has no score. TBP's eligibility is to be reworked to criteria (TBP NOTES), which may close this.
- **Innovation, broader**: any contribution that improves how steps are executed, such as revising the process or its terminology, documentation, a new method, tool or material, or improving another agent's work, credited to whoever made it. SNN's is narrower, a new option; the two need settling before SPD takes one.

## From testing (SPD2)

Faults the tests found in the model's forecast. The changes proposed for each are in test_apps/SPD2/IMPLEMENTATION-CHANGES.md.

- **Times below zero**: the fit can give a step a time below zero. This happens in 2% to 12% of step samples in most sources and up to half at some steps (DSLIB IT's kick-off 52%, MSHA's abatement 34%). Some step medians fall below zero too (MSHA 38 of 590, the permits 30 of 539). The worst case is the Cincinnati fleet, measured in days with most records at zero: 29.5% of step samples and the medians of 104 of 410 step forecasts are below zero (2026-12-23). No project's total falls below zero.
- **No forecast where nothing is alike**: categorical descriptors leave a project unforecast when no past project shares its values. Washington forecasts 240 of 500 and MLPerf 220 of 500 (2026-12-23).
- **A given estimate is dropped at the first like record**: where like projects are rare, a wrong estimate lasts (Washington and Taipei still pay for it at 200 records). Where they are common, one record replaces it, and one record is a poor guide.
- **Steps still running are missing from the past**: the past holds only steps that have ended, so it lacks the slowest. As a result, forward forecasts run short in the permits, the courts, the loans and the outbreaks.
- **Too narrow forward**: the limit at r is read as if the few records were the whole spread. Forward, the share over r 0.8 is 0.33 to 0.53 where 0.20 is nominal (the permits 0.53, the outbreaks 0.41, the courts 0.40, MLPerf 0.35).
- **Exact matching on every categorical value leaves too few like cases**: on the Hugging Face hub's scores a model matches past models on five or six categorical values at once, and most have one like case or none, so the numbers have nothing to scale. SPD2 now lets go of the rarest value, one at a time, until 20 like cases match (a dataset setting, the hub's scores only): error on the whole project falls on all six scores (MMLU-PRO 29% to 11%, BBH 35% to 12%), most of it from the base's score being read (2026-12-23). SPD's distribution matches exactly.
- **A context is used however few records it holds**: a context that splits the projects finely makes the forecast worse (the machine shop's shift, 36% to 69%).
- **A step done but never recorded reads as not done**: a source may see only some of the steps a need necessitates. On the Hugging Face hub, 1,220 of 2,456 fine-tunes, 941 of 1,709 merges and 982 uploads have no record (no base named, or the card gone), though every model is finished. SPD has no way to mark a step done but unobserved, so these projects read as unfinished (2026-12-23).
