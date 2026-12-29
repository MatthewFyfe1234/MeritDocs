"""A project, Project_i = (T-hat, {(C(j), a_j)}, tau_i): its selection, its jobs' contracts each with the
   agent a_j it binds, bottom until one takes it, and its records. Derived from these: the offer, its
   steps' forecasts, its contracts C(j) offered to Elig(j) and its own value for each metric, at any time t
   during execution; and the delivery, its records accumulated. Built on both the structure (the
   project's process G_T-hat) and the analysis (forecasts, accumulation, eligibility)."""

from dataclasses import dataclass, field, replace

from business.analysis.accumulation import (accumulate, add_job_orders, along, arriving, into_star,
                                            product_values, total, values_of)
from business.analysis.choosing import preferred
from business.analysis.exposure import each, eligible, gained
from business.analysis.forecasting import (DrawnOn, delivered_value, distribution, level, overrun, percentile,
                                           product_value, recorded_value)
from business.implementation.contexts import (CONTEXTS, agent_samples, context_of, eligible_samples, further,
                                              in_context, in_context_or_wider, matching, used_samples)
from business.implementation.drawn_on import conditioned
from business.implementation.ordering import ordering
from business.implementation.records import stands_in
from business.implementation.fitting.refining import refined
from business.structure.process import OUTSIDE, requirements
from business.structure.derivation import ProjectProcess, derive, inputs, job_steps, outputs, reaches, served
from business.structure.resources import covers, in_window, qualified
from business.structure.specification import with_derived


@dataclass
class Contract:
    """C(j) = (T-hat_j, in(j), out(j), Qual(j), phi(j)): the unit offered for self-selection, a job within the
       project's process."""
    job: str                                     # j
    inputs: list                                 # in(j), the products it draws
    outputs: list                                # out(j), the products it supplies
    forecasts: dict                              # phi(j), {metric name: forecast value}
    qualifications: dict = field(default_factory=dict)   # Qual(j), {context: {name}}, the agents' skillsets
                                                         # under "agent", the tool functions F(j) under "tool"
                                                         # (see process.requirements)
    selection: list = field(default_factory=list)   # T-hat_j, the ids of the node instances that necessitate
                                                    # any of its steps, and their ancestors


@dataclass
class Binding:
    """(C(j), a_j): a contract and the agent it binds, the one that self-selected it from Elig(j); a_j is
       None, bottom, while the contract is offered and not yet taken. Its forecasts phi(j) stand as agreed
       until the contract is re-issued (see reissue), and it binds its holder until every step of the job is
       complete (see fulfilled)."""
    contract: Contract                           # C(j)
    agent: str | None                            # a_j, in Elig(j); None until one takes it


@dataclass
class Project:
    """Project_i = (T-hat, {(C(j), a_j)}, tau_i): a project as the model holds it, its selection, its jobs'
       contracts each with the agent it binds, and its records in the trace. Each part grows during
       execution: the selection extends to T-hat_t, contracts are taken and re-issued, and records
       accumulate. Everything else, its process, forecasts and value, is derived from these (see Offer,
       Delivery)."""
    id: str                                      # i
    selection: object                            # T-hat_t, the selection at time t (a Selection)
    contracts: dict                              # {(C(j), a_j)}, a Binding by each job's id: the terms as
                                                 # agreed, which progress is read against
    records: list                                # tau_i, the project's records


@dataclass
class Offer:
    """The project at time t, derived from its selection and the trace: the forecast that offers its
       contracts and, during execution, reads its progress. Each step of G_T-hat with its forecasts, each
       job's contract C(j) as offered at t and the agents Elig(j) it is offered to, and the project's own
       value for each metric, X_m^t, recorded values standing in for forecasts at the steps complete by
       t, K_t. Read it for the forecast, the records included; read Delivery for what has happened."""
    process: ProjectProcess                      # G_T-hat, its steps N_T-hat
    forecasts: dict                              # forecast(s, m, r, c), {step: {metric: value}}
    contracts: dict                              # C(j), each job's by its id, the terms as offered at t,
                                                 # recomputed; a taken contract's agreed terms, which
                                                 # progress is read against, are Project.contracts'
    eligible: dict                               # Elig(j, T-hat), each job's set of agent ids by its id
    total: dict                                  # X_m^t(N_T-hat, A_T-hat) read at r, {metric: value}
    accumulated: dict                            # X_m^t(star) read at r, {metric: value}, path metrics only
    value: dict                                  # the project's own value, {metric: value}: accumulated
                                                 # where the metric runs along paths (time: the length of
                                                 # the critical path), its total otherwise
    median: dict                                 # the steps' forecasts read at the median, Q_0.5, {step:
                                                 # {metric: value}}, for judging a forecast's error against
                                                 # what was recorded
    median_value: dict                           # the project's own value read at the median, {metric:
                                                 # value}
    samples: dict                                # the project's own value, sample by sample, {metric:
                                                 # [values]}, for reading it at any r
    step_samples: dict                           # each step's forecast, y_m(s), sample by sample, {step:
                                                 # {metric: [values]}}
    job_samples: dict = None                     # the distribution behind each contract's phi(j), sample by
                                                 # sample, {job: {metric: [values]}}, for reading it at any r
    preferred: dict = None                       # where priorities are given, each job's eligible agents in
                                                 # order of preference, {job: [(agent, V(a))]}, the order its
                                                 # contract is offered in
    tools: dict = None                           # the tools qualified at each step requiring a function,
                                                 # Qual_g(s), {step: [tool id]}, in order of preference where
                                                 # priorities are given
    materials: dict = None                       # the materials qualified at each step requiring any
                                                 # qualification of them, Qual_w(s), {step: [material id]}, as tools


@dataclass
class Delivery:
    """A project as far as it has been executed: the recorded values, y_m(s, i), at each step complete,
       K_t, a step complete once its outputs are recorded (see completed), any metric not recorded then left
       unrecorded;
       the steps ready to execute next; and, for each metric accumulated along paths, when each step's
       inputs arrived, at the steps complete and those ready, and the value accumulated at the steps
       complete, X_m(v); for time, when each step started and finished, and when each ready step can
       start. Read it for what has happened; read Offer for the forecast at t, the records included.

       A metric's delivered value is given only once every step it is measured at has a record. A step
       complete with the metric left unrecorded leaves it with none: nothing to report as delivered, not
       an unfinished project, while Offer's X_m^t still covers it from that step's forecast."""
    recorded: dict                               # y_m(s, i), {step: {metric: value}}, the steps in K_t
    agents: dict                                 # the agents a its records name at each job's steps, {job:
                                                 # set}, the holder and any others (a crew, a handover)
    gained: dict                                 # the exposure n_a(s) each of them gained at the steps
                                                 # complete, {agent: {step: {measure name: amount}}}
    ready: list                                 # the steps not complete whose predecessors in G_T-hat^J
                                                 # all are
    arrived: dict                                # {metric: {step: value}}, path metrics only
    accumulated: dict                            # X_m(v), {metric: {step: value}}, path metrics only
    value: dict                                  # the project's own value, {metric: value}, as in Offer
    complete: bool = False                       # every step of the selection complete, K_t = N_T-hat_t
    steps_complete: list = None                  # K_t, the steps complete (see completed)
    outside_window: dict = None                  # the times of records made outside a time window their step
                                                 # requires, Qual_t(s), {step: [time]}


def contract(j, project, G, runs, r, complete=frozenset(), selection=None, mu=None):
    """C(j) = (T-hat_j, in(j), out(j), Qual(j), phi(j)) for job j in the project, phi(j) read at Q_r, or Q_1-r
       where more is better (see level), from runs, the distribution behind it (see job_distribution).

       complete   the steps complete, K_t: a contract offered or re-issued during execution covers only the
                  job's steps not yet complete, those complete staying with the agent that executed them
       selection  T-hat, and mu the mapping, for T-hat_j: the instances that necessitate any of the job's steps
                  and their ancestors (see derivation.served); none where not given

       Qual(j) is the union of Qual_c(s) over S_j (see process.requirements)."""
    S_j = job_steps(j, project, G) - set(complete)
    forecasts = {m: percentile(samples, level(r, G.metrics[m].better)) for m, samples in runs.items()}
    qualifications = requirements(G.steps[s] for s in S_j)
    T_j = [] if selection is None else sorted({x.id for s in S_j for x in served(s, selection, mu)})
    return Contract(j, inputs(j, project, G), outputs(j, project, G), forecasts, qualifications, T_j)


def performing(j, elig, criteria, sample, r, G):
    """The agents of elig meeting each floor on performance applying to job j: criteria gives (step, metric,
       floor) at the job's steps, and sample(s, m, a) the agent's forecast there (see agent_samples), read at
       the risk level; an agent is kept where no forecast exceeds its floor, falls below it where more is better
       (see overrun). A criterion with no forecast is not applied."""
    kept = set(elig)
    for s, m, floor in criteria:
        if G.steps[s].job != j:
            continue
        for a in sorted(kept):
            found = sample(s, m, a)
            if found is not None and overrun(percentile(found, level(r, G.metrics[m].better)), floor,
                                             G.metrics[m].better):
                kept.discard(a)
    return kept


def product_samples(e, m, i, trace, selections, mu, T, memo=None, heuristic=None, recorded=None, **options):
    """y_m(e) ~ F_m(theta(D), e, c), sample by sample, as a tuple: product e's metric m fitted from its own
       records at the step delivering it, src(e) (see distribution's product), starting from the product's
       heuristic, its formula (see product_value). Where there are records, the fit, drawn on at h / (h + k) against the
       heuristic where heuristic gives k and the product has a formula for m, h the past projects with
       records of it; the fit alone otherwise. The heuristic alone, one value, where there are none, and for a
       product from outside the process, with no step in it to record it; None where neither gives a value.
       recorded, the (step, product) pairs with records in the trace, spares a fit where there are none."""
    given = product_value(e, m, i, selections, mu)
    if e.src is OUTSIDE or (recorded is not None and (e.src, e.product) not in recorded):
        return given
    found = distribution(e.src, m, i, trace, selections, mu, T, memo=memo, product=e.product, **options)
    if found is None:
        return given
    if given is not None and heuristic is not None:
        h = len({rec.project for rec in trace if rec.step == e.src and rec.metric == m and rec.product == e.product}
                - {i})
        found = refined(found, given, h, heuristic, f"product|{e.src}|{e.product}|{m}")
    return tuple(found)


def naming(field, ids):
    """A context naming any of a set of agents, tools or materials (a record's field, "agents", "tools" or
       "materials"), as context(record): such as the agents holding a certificate, or the tools of a batch,
       from their secondary context (see resources.having)."""
    ids = frozenset(ids)
    return lambda rec: bool(getattr(rec, field) and getattr(rec, field) & ids)


def job_distribution(j, project, G, own, operators=None, products=None, order=None, complete=frozenset(),
                     valued=None):
    """The distribution behind phi(j), sample by sample, {metric: samples}: each metric accumulated over the
       job's steps not yet complete, its total X_m(S_j), or, for a metric accumulated along paths, along those
       steps alone and the products they make leaving the job, so that its time is the job's own duration, not
       including any wait for its inputs. Each
       forecast is then a percentile of the sum, rather than a sum of the steps' percentiles.

       own        y_m(s) with the agents in Elig(j) as context (see eligible_samples), each metric's
                  samples at each of the project's steps, {metric: {step: samples}}
       operators  the Operators of each metric accumulated along paths, {metric: Operators}; any other
                  metric is totalled over the job's steps, X_m(S_j)
       products   y_m(e) for each path metric, by the pair of steps each product joins, {metric: {(u, v):
                  [values]}} (see product_values)
       order      one ordering of the project's steps, from which each job's order is assumed (see
                  ordering)
       complete   the steps complete, K_t, left out
       valued     the values of the products the job's steps make, {metric: [values]}, summed into its
                  total, X_m(S_j, E_j)"""
    operators, products, valued = operators or {}, products or {}, valued or {}
    S_j = job_steps(j, project, G) - set(complete)
    found = {}
    for m, samples in own.items():
        if not any(s in samples for s in S_j):
            continue                                     # measured at none of the job's steps
        if m not in operators:
            found[m] = total(samples, S_j, valued.get(m, ()))
            continue
        ops = operators[m]
        S_m = {s for s in S_j if s in samples}           # the job's steps measuring m (2026-12-23: the speedrun's
        ordered = along(project, G, ops, order)          # Research lane, Devise in days and Train in minutes)
        alone = ProjectProcess(S_m, {(u, v) for u, v in ordered.precedence if u in S_m and v in S_m})
        within = {(u, v): y for (u, v), y in products.get(m, {}).items() if u in S_m and v in S_m}
        X, _ = accumulate(alone, {s: samples[s] for s in S_m}, within, ops)
        runs = [ops.merge_identity] * len(next(iter(X.values())))
        for s in S_m:
            runs = [ops.merge(a, b) for a, b in zip(runs, X[s])]
        # and the products the job makes that leave it, each its source's value extended by its own (2026-12-29:
        # phi(j) takes in the products its steps make; before, only those passed between them)
        for (u, v), ys in products.get(m, {}).items():
            if u in S_m and (v is OUTSIDE or v not in S_j):
                for y in values_of(ys):
                    runs = [ops.merge(a, ops.extend(b, c)) for a, b, c in
                            zip(runs, X[u], y if isinstance(y, tuple) else [y] * len(runs))]
        found[m] = runs
    return found


def project(i, r, T, G, mu, selections, agents, trace, floors=None, credited=None, given=None,
            operators=None, order=None, uses=None, combine=None, memo=None, contexts=None, ready=None, like=None,
            holders=None, committed=None, step_contexts=None, least=1, weigh=None, drawn=None, heuristic=None,
            performance=None, priorities=None, tools=None, materials=None):
    """The Offer for project i at time t, its selection T-hat_t being selections[i], everything read at r:
       the steps' forecasts and the project's value with the empty context, pooling over who will do the
       work, but at a step given a context c once it is ready; each contract's forecasts with the agents in
       Elig(j) as context (see eligible_samples). Derived descriptors take their values where the selection
       leaves them unbound (see specification.with_derived).

       floors     each floored node's lambda_x,d, (descriptor, floor) by the node's id (see eligible)
       credited   exposure credited by hand, n-tilde_a(s), by (agent id, step id)
       given      a given forecast, taken where the trace gives no fit at a step, from a heuristic or an
                  expert's judgement, by (step id, metric)
       operators  the Operators of each metric accumulated along paths, {metric: Operators}
       order      one ordering of the project's steps (see ordering)
       uses       what influences each metric, {metric: uses} (see distribution), all where none is
                  given
       combine    how each metric combines a descriptor's values over several instances, {metric:
                  combine} (see distribution), sum where none is given
       like       the like cases each metric's forecast needs, {metric: k} (see distribution), any where none
       memo       the past projects' descriptors and records by step (see points), to share between
                  projects forecast from the same past and selections, a project's own records left
                  out as it is forecast
       contexts   the context each step is forecast in once ready, {step: name} (see CONTEXTS)
       ready      when each of the project's steps became ready, {step: time}, those not yet ready
                  absent; a step with a context is forecast from the past records whose step became
                  ready in the same context, the weekday, say
       holders    each job's contract holder a_j, {job: agent}, once the contracts are taken: the
                  project's own value then has an agent holding several jobs perform all their steps in
                  turn (see add_job_orders), an implementation's choice the paper leaves to scheduling;
                  the contracts offered here are recomputed, those taken standing as agreed (see reissue)
       committed  y_m(s, i) at the steps complete by t, K_t, {step: {metric: value}}: each recorded value
                  stands in for its step's distribution, y_m^t(s), so the project's value and totals are
                  its forecasts at t, X_m^t, the mechanism that forecasts the project controlling it; a
                  metric not recorded at a complete step keeps its distribution
       step_contexts  further contexts read from the trace at each step, {step: context(record)}, such as
                  the load on the step or the agent's day, each joining the step's time context; one
                  function per context and step from call to call, so the memo keeps its records (see
                  context_of)
       least      where fewer than least past projects match a step's context, its time context or a
                  further one, the wider context's forecast is taken in its place, the fallback; 1, the
                  context's alone wherever it has any; either way the wider one's where it matches none (see
                  in_context_or_wider)
       weigh      where given, k: each step context is weighted against the wider one at h / (h + k), h
                  its past projects at the step (see weighted), in place of filtering with the fallback
       drawn      the metrics of the products each metric's fit draws on, P(s), {metric: [DrawnOn]}: at each
                  step a product named reaches from another of the project's steps, the product's metric
                  joins the fit, its own fit's samples where it is forecast (see product_samples), read
                  sample by sample (see conditioned); none where not given
       heuristic  where given, k: a given forecast, and a product's formula, is refined by the records rather
                  than replaced, the fit's samples drawn on at h / (h + k), h the past projects with records of
                  the metric, the given value otherwise (see refined); where not given, the given forecast
                  stands only where there are no records
       performance  floors on performance, {node id: [(metric, floor)]}, or one (metric, floor): at each step
                  the node necessitates, an agent eligible only where its forecast there, read at r, is within
                  the floor (see performing)
       priorities pi, {metric: share}: each job's eligible agents put in order of preference, V(a), their
                  forecasts for the job valued against the contract's (see choosing.preferred), the order the
                  contract is offered in, first refusal going down it (see take)
       tools      the tools, and materials the materials, each by its id, for those qualified at each step,
                  Qual_g(s) and Qual_w(s) (see resources.qualified); with priorities, each step's in order of
                  preference, V(o), each forecast from the records naming it (see used_samples)

       A metric is offered only where every step of the project it is measured at has a forecast for
       it, since its contracts and the project's own value need them all. A metric that depends on
       another is read at the other's value at the step: the value recorded there in project i, or else
       the median of its forecast, until one is chosen. Each forecast is read at Q_r, or Q_1-r where
       more is better (see level)."""
    floors, credited, given, operators = floors or {}, credited or {}, given or {}, operators or {}
    uses, combine, contexts, ready, like = uses or {}, combine or {}, contexts or {}, ready or {}, like or {}
    committed = committed or {}
    derived = with_derived(selections[i], T)             # derived descriptors' values, where a new selection
    if derived is not selections[i]:                     # leaves them unbound
        selections = {**selections, i: derived}
    process = derive(selections[i], mu, G)
    context = {s: in_context(name, CONTEXTS[name](ready[s])) for s, name in contexts.items()
               if s in process.steps and ready.get(s)}

    drawn, performance = drawn or {}, performance or {}
    own = {}
    memo = {} if memo is None else memo                  # past projects' descriptors, read once for all metrics
    mine = None                                          # the project's own records, read once where needed
    read_at = {}                                         # each step's inputs, {(m, s): (depends, at, names, values)}
    plain = {}                                           # where a step follows its inputs run by run, its samples
                                                         # with them read at one value, {(m, s): samples}
    # A_T-hat, the project's products: those its steps make and those from outside that reach them
    arcs = [e for e in G.arcs if e.src in process.steps or (
        e.src is OUTSIDE and any(reaches(e, v, process.steps, G) for v in process.steps))]
    recorded = products_recorded(trace, memo)
    fits = {}                                            # y_m(e), each product's samples, {(product, src, m): samples}

    def of_product(e, m):
        """y_m(e) for product e in this project, its own fit or formula (see product_samples), read once."""
        key = (e.product, e.src, m)
        if key not in fits:
            fits[key] = product_samples(e, m, i, trace, selections, mu, T, memo, heuristic, recorded,
                                        combine=combine.get(m), like=like.get(m))
        return fits[key]

    def chosen(d, s, m=None, so_far=None):
        """The value an input to step s is read at: a metric depended on, recorded there in project i, else the
           median of its forecast; a DrawnOn, the product's value recorded in project i (its own records at its
           step, else, where it carries the metric, the step's, committed or in the trace); else its forecast,
           its own fit's samples where it has them, else, where it carries the metric, the delivering step's.
           A step's own value never stands in for a product's (2026-12-29, see DrawnOn)."""
        nonlocal mine
        if d is None:
            return None
        if mine is None:
            mine = [r for r in trace if r.project == i]
        if isinstance(d, DrawnOn):
            y = None if d.product is None else recorded_value(mine, d.step, i, d.metric, product=d.product)
            if y is None and d.carried:
                y = committed.get(d.step, {}).get(d.metric)
                y = recorded_value(mine, d.step, i, d.metric) if y is None else y
            if y is not None:
                return y
            for e in arcs:
                if e.product == d.product and e.src == d.step and (d.step, d.product) in recorded:
                    v = of_product(e, d.metric)
                    if isinstance(v, tuple):
                        return list(v)
            if not d.carried:
                return None
            return (so_far or {}).get(d.step) if d.metric == m else own.get(d.metric, {}).get(d.step)
        y = recorded_value(mine, s, i, d)
        if y is None and s in own.get(d, {}):
            y = percentile(own[d][s], 0.5)
        return y

    def drawn_at(m, s):
        """P(s) for metric m: each DrawnOn drawn names for m whose product reaches s from another of the
           project's steps."""
        found = set()
        for d in drawn.get(m, ()):
            for e in G.arcs:
                if (e.product == d.product and e.src in process.steps and e.src != s and e.src == d.step
                        and reaches(e, s, process.steps, G)):
                    found.add(d)
        return sorted(found, key=lambda d: (d.step, d.metric, str(d.product)))

    def inputs_at(m, metric, s, so_far):
        """depends and at for distribution at step s, with the names and values behind them: the metric depended
           on, as it always was, and the drawn-on products' metrics, each read at its median where forecast."""
        if not drawn.get(m):
            return metric.depends, chosen(metric.depends, s), (), ()
        names = list(_dependence(metric.depends))
        values = [chosen(d, s) for d in names]
        if None in values:
            return metric.depends, None, (), ()
        for d in drawn_at(m, s):
            v = chosen(d, s, m, so_far)
            if v is not None:
                names.append(d)
                values.append(v)
        if not names:
            return None, None, (), ()
        at = tuple(percentile(v, 0.5) if isinstance(v, list) else v for v in values)
        return tuple(names), at, tuple(names), tuple(values)

    # A metric others depend on, or draw on through a product, is forecast before them, at any depth: each after
    # every metric it reads, ties in the order G lists them
    needs = {m: (set(_dependence(metric.depends)) | {d.metric for d in drawn.get(m, ()) if d.metric != m}) & set(G.metrics)
             for m, metric in G.metrics.items()}
    depth = {}

    def deep(m, seen=()):
        if m not in depth:
            depth[m] = 1 + max((deep(n, seen + (m,)) for n in needs[m] if n not in seen), default=-1)
        return depth[m]
    rank = {m: k for k, m in enumerate(G.metrics)}
    moved = {}                                           # each step's move with its inputs, run by run, {(m, s): [shift]}
    for m, metric in sorted(G.metrics.items(), key=lambda kv: (deep(kv[0]), rank[kv[0]])):
        if metric.kind != "numerical":
            continue                                     # a categorical metric is not offered (see distribution)
        in_order = ordering(process, order) if drawn.get(m) else process.steps   # a step after those it draws on
        steps = [s for s in in_order if metric.steps is None or s in metric.steps]
        options = lambda s, depends, at: dict(uses=uses.get(m), combine=combine.get(m), like=like.get(m),
                                              given=given.get((s, m)), depends=depends, at=at)
        samples = {}
        for s in steps:
            depends, at, names, values = read_at[(m, s)] = inputs_at(m, metric, s, samples)
            sample = lambda at, s=s, depends=depends: in_context_or_wider(
                s, m, i, trace, selections, mu, T, context.get(s), least, memo, **options(s, depends, at))
            found = conditioned(sample, names, values, at)
            if found is not None and names and any(isinstance(v, list) for v in values):
                plain[(m, s)] = sample(at)
            if found is not None and heuristic is not None and given.get((s, m)) is not None:
                found = refined(found, given[(s, m)], matching(s, None, i, trace, memo, m), heuristic,
                                f"heuristic|{s}|{m}")
            samples[s] = found
        for s, extra in (step_contexts or {}).items():  # a further context at the step, filtered or weighted
            if s not in samples or samples[s] is None:
                continue
            joined = context_of(memo, ("step", s, extra), extra, context.get(s))
            base = plain.get((m, s), samples[s])         # read at one value, then shifted run by run as before
            found = further(s, m, base, joined, i, trace, selections, mu, T, memo, least, weigh, f"step {s}",
                            **options(s, *read_at[(m, s)][:2]))
            if found is None:                            # too few past projects in it: the step's as it was
                continue
            if (m, s) in plain:                          # the step's move with its inputs, run by run, kept
                shift = [a - b for a, b in zip(samples[s], plain[(m, s)])]
                plain[(m, s)] = found
                found = [y + d for y, d in zip(found, shift)]
            samples[s] = found
        if samples and all(x is not None for x in samples.values()):
            own[m] = samples
            moved.update({(m, s): [a - b for a, b in zip(samples[s], plain[(m, s)])] for s in samples
                          if (m, s) in plain})

    def shifted(m, s, found):
        """Samples at a step that follows its inputs run by run, read with the inputs at one value (an agent's, a
           contract's), moved as the step's own are, so they carry the inputs' uncertainty too."""
        if (m, s) not in moved or found is None:
            return found
        return [y + d for y, d in zip(found, moved[(m, s)])]
    forecast_of = {m: dict(steps) for m, steps in own.items()}       # each step's forecast, before any record

    jobs = {G.steps[s].job for s in process.steps}
    elig = {j: eligible(j, process, i, G, agents, trace, floors, credited, selections, mu, memo) for j in jobs}

    def for_agent(s, m, a):
        """y_m(s) with agent a as context (see agent_samples)."""
        if m not in own or s not in own[m]:
            return None
        depends, at = read_at[(m, s)][:2]
        return shifted(m, s, agent_samples(s, m, a, plain.get((m, s), forecast_of[m][s]), i, trace, selections, mu,
                                           T, context.get(s), memo, uses=uses.get(m), combine=combine.get(m),
                                           like=like.get(m), given=given.get((s, m)), depends=depends, at=at))
    if performance:                                      # floors on performance, at the steps their nodes necessitate
        criteria = sorted({(s, metric, floor) for x, floors in performance.items() for metric, floor in each(floors)
                           if any(y.node == x for y in selections[i].instances.values())
                           for s in mu.steps[x] if s in process.steps})
        elig = {j: performing(j, elig[j], criteria, for_agent, r, G) for j in jobs}

    # phi(j)'s forecasts: each step's with the agents in Elig(j) as context, drawing on everyone's where
    # their records are few (see eligible_samples)
    for_contract = {m: {s: shifted(m, s, eligible_samples(s, m, plain.get((m, s), samples), elig[G.steps[s].job], i,
                                                          trace, selections, mu, T, context.get(s), memo,
                                                          uses=uses.get(m), combine=combine.get(m), like=like.get(m),
                                                          given=given.get((s, m)), depends=read_at[(m, s)][0],
                                                          at=read_at[(m, s)][1]))
                        for s, samples in steps.items()}
                    for m, steps in own.items()}

    for s, values in committed.items():                              # y_m^t(s): a committed step's record
        for m, y in values.items():
            if m in own and s in own[m] and isinstance(y, (int, float)):
                own[m][s] = [y] * len(own[m][s])

    # y_m(e), each product's value, its own fit or formula (see product_samples): a committed product's record
    # standing in for it, as a step's does
    def value_of(e, m):
        if e.src in committed:
            y = recorded_value(mine if mine is not None else [r for r in trace if r.project == i], e.src, i, m,
                               product=e.product)
            if y is not None:
                return y
        return of_product(e, m)
    products = {m: product_values(process, G, m, operators[m], lambda e, m=m: value_of(e, m))
                for m in own if m in operators}

    # the steps' values summed, sample by sample, with the products' values, X_m(N_T-hat, A_T-hat), each product
    # by one of its arcs, so one carried to several steps counts once (2026-12-29; before, once an arc)
    made = list({(e.src, e.product): e for e in arcs}.values())
    summed = {m: total(own[m], process.steps, [v for e in made if (v := value_of(e, m)) is not None]) for m in own}
    runs = dict(summed)                                              # the project's value, sample by sample
    for m in own:
        if m in operators:
            ordered = along(process, G, operators[m], order, holders)
            runs[m] = accumulate(ordered, own[m], products[m], operators[m], order)[1]
    at = {m: level(r, G.metrics[m].better) for m in own}
    # E_j, the products each job's steps not yet complete make, their values summed into its contract's totals
    valued = {j: {m: [v for e in made if e.src in job_steps(j, process, G) - set(committed)
                      and (v := value_of(e, m)) is not None]
                  for m in own if m not in operators}
              for j in jobs}
    js = {j: job_distribution(j, process, G, for_contract, operators, products, order, set(committed), valued[j])
          for j in jobs}
    totals = {m: percentile(summed[m], at[m]) for m in own}
    accumulated = {m: percentile(runs[m], at[m]) for m in own if m in operators}
    contracts = {j: contract(j, process, G, js[j], r, set(committed), selections[i], mu) for j in jobs}
    ranked = None
    if priorities:                                       # each job's eligible agents valued on their own forecasts
        better = {m: G.metrics[m].better for m in own}
        ranked = {}
        for j in jobs:
            options = {}
            for a in sorted(elig[j]):
                mine_j = {m: {s: for_agent(s, m, a) for s in steps if G.steps[s].job == j} for m, steps in own.items()}
                mine_j = {m: {s: v for s, v in steps.items() if v is not None} for m, steps in mine_j.items()}
                runs_a = job_distribution(j, process, G, {m: v for m, v in mine_j.items() if v}, operators, products,
                                          order, set(committed), valued[j])
                options[a] = {m: percentile(v, at[m]) for m, v in runs_a.items()}
            ranked[j] = preferred(options, priorities, better, contracts[j].forecasts)

    def for_item(s, m, field, g):
        """y_m(s) with tool or material g as context (see used_samples)."""
        depends, at_ = read_at[(m, s)][:2]
        return shifted(m, s, used_samples(s, m, field, g, plain.get((m, s), forecast_of[m][s]), i, trace, selections,
                                          mu, T, context.get(s), memo, uses=uses.get(m), combine=combine.get(m),
                                          like=like.get(m), given=given.get((s, m)), depends=depends, at=at_))

    def usable(items, kind):
        """The items qualified at each step requiring any qualification of their kind, {step: [id]}, none for a
           step whose qualified tools do not between them provide all its functions (covers); where priorities are
           given, in order of preference, V(o), each valued on its forecasts at the step against the step's (see
           choosing.preferred), else by id."""
        found = {s: sorted(g for g, item in items.items() if qualified(item, G.steps[s])) for s in sorted(process.steps)
                 if any(q.context == kind for q in G.steps[s].requires)}
        if kind == "tool":
            found = {s: ids if covers([items[g] for g in ids], G.steps[s]) else [] for s, ids in found.items()}
        if not priorities:
            return found
        better = {m: G.metrics[m].better for m in own}
        for s, ids in found.items():
            measured = [m for m in own if s in forecast_of[m] and forecast_of[m][s] is not None]
            if len(ids) < 2 or not measured:
                continue
            options = {g: {m: percentile(v, at[m]) for m in measured if (v := for_item(s, m, kind + "s", g)) is not None}
                       for g in ids}
            typical = {m: percentile(forecast_of[m][s], at[m]) for m in measured}
            found[s] = [g for g, _ in preferred(options, priorities, better, typical)]
        return found
    return Offer(
        tools=usable(tools or {}, "tool"),
        materials=usable(materials or {}, "material"),
        process=process,
        forecasts={s: {m: percentile(forecast_of[m][s], at[m]) for m in own if s in own[m]}
                   for s in process.steps},
        contracts=contracts,
        preferred=ranked,
        job_samples=js,
        eligible=elig,
        total=totals,
        accumulated=accumulated,
        value={**totals, **accumulated},
        median={s: {m: percentile(forecast_of[m][s], 0.5) for m in own if s in own[m]} for s in process.steps},
        median_value={m: percentile(runs[m], 0.5) for m in own},
        samples=runs,
        step_samples={s: {m: forecast_of[m][s] for m in own if s in own[m]} for s in process.steps},
    )


def deviations(offered, recorded, r, G):
    """The complete steps that deviate: each step's numerical metrics whose recorded value y_m(s, i) lies
       beyond forecast(s, m, r, c), above it, or below it where more is better, {step: [metric]}. About a
       share 1 - r of well-forecast steps deviate by design, so deviation is better read at the job or
       project level. offered is an Offer, recorded a Delivery's recorded values."""
    found = {}
    for s, values in recorded.items():
        for m, y in values.items():
            samples = offered.step_samples.get(s, {}).get(m)
            if samples is None or not isinstance(y, (int, float)):
                continue
            better = G.metrics[m].better
            if overrun(y, percentile(samples, level(r, better)), better):
                found.setdefault(s, []).append(m)
    return found


def take(j, agent, offered, refused=None):
    """(C(j), a_j): C(j) taken by the agent that self-selects it, becoming binding on it, its forecasts
       standing as agreed. The contract is offered only to the agents in Elig(j), so any other raises
       ValueError. Where the offer puts them in order of preference (Offer.preferred), it is offered down that
       order, each agent having first refusal: refused gives those before agent that have declined it, and
       one before it that has not raises ValueError. With refused None, the order is not enforced, as for a
       contract re-issued to its holder."""
    if agent not in offered.eligible.get(j, set()):
        raise ValueError(f"{agent!r} is not eligible for job {j!r}")
    if refused is not None and offered.preferred and offered.preferred.get(j):
        ahead = [a for a, _ in offered.preferred[j]]
        ahead = ahead[:ahead.index(agent)] if agent in ahead else ahead
        if set(ahead) - set(refused):
            raise ValueError(f"{sorted(set(ahead) - set(refused))[0]!r} has first refusal of job {j!r}")
    return Binding(offered.contracts[j], agent)


def extends(j, before, after, mu, G):
    """Whether an extension from selection before, T-hat, to after, T-hat', touches job j: it adds steps to
       the job, or an instance of a node that maps to the job's steps, adding its descriptor values there,
       or changes the job's inputs or outputs, so the contract must be re-issued."""
    was, now = derive(before, mu, G), derive(after, mu, G)
    instances = lambda S, at: {x.id for x in S.instances.values() if mu.steps[x.node] & at}
    ends = lambda e: (e.product, e.src, e.tgt)
    had = job_steps(j, was, G)
    return (bool(job_steps(j, now, G) - had) or bool(instances(after, had) - instances(before, had))
            or {ends(e) for e in inputs(j, was, G)} != {ends(e) for e in inputs(j, now, G)}
            or {ends(e) for e in outputs(j, was, G)} != {ends(e) for e in outputs(j, now, G)})


def reissue(j, held, offered, before=None, after=None, mu=None, G=None):
    """The contract held, held a Binding, once the selection has grown from before to after. Where the
       extension touches the job (see extends), C(j) is re-issued with phi(j) recomputed, over the job's
       steps not yet complete where offered was given the steps complete (project's committed): to the same
       agent where it is in Elig(j, T-hat'), None where it is not, the job then offered again to Elig(j,
       T-hat') (a handover, the steps complete staying with the agent that executed them). Otherwise the contract
       stands as agreed, binding on its holder until every step of the job is complete. With no selections
       given, it is re-issued."""
    if before is not None and not extends(j, before, after, mu, G):
        return Binding(replace(offered.contracts[j], forecasts=held.contract.forecasts), held.agent)
    return take(j, held.agent, offered) if held.agent in offered.eligible.get(j, set()) else None


def fulfilled(j, process, complete, G):
    """Whether job j's contract is fulfilled: every step of the job in the project is complete, in K_t
       (a Delivery's steps_complete), so it no longer binds its holder."""
    return all(s in complete for s in job_steps(j, process, G))


def holding(i, selection, taken, trace):
    """Project_i = (T-hat, {(C(j), a_j)}, tau_i), from the selection, the contracts by job, each a Binding (its
       agent None where not yet taken), and the trace, of which the project's records are kept."""
    return Project(i, selection, dict(taken), [r for r in trace if r.project == i])


def delivery(i, process, G, mu, selections, trace, operators=None, order=None, floors=None, holders=None):
    """Project i's Delivery, as far as it has been executed: its records y_m(s, i) at each step complete,
       combined for each metric, the agents they name at each job's steps and the exposure each gained
       there, the steps ready next, and the metrics accumulated along paths, as the forecasts are, over
       the recorded values instead of samples.

       A step is complete once its outputs are recorded, K_t (see completed), and ready once every step before
       it in G_T-hat^J is, records made outside a time window the step requires flagged (see in_window),
       one agent performing a job's steps in turn, and an agent holding several jobs all of theirs.

       operators  the Operators of each metric accumulated along paths, {metric: Operators}
       order      the order the steps were executed in (see ordering)
       floors     each floored node's lambda_x,d, (descriptor, floor) by the node's id, which exposure is
                  measured in (see gained)
       holders    each job's contract holder a_j, {job: agent}, where the contracts are taken (see
                  add_job_orders)"""
    operators, floors = operators or {}, floors or {}
    recorded = {}
    for s in process.steps:
        values = {m: y for m in G.metrics if (y := recorded_value(trace, s, i, m)) is not None}
        if values:
            recorded[s] = values
    K = completed(i, process, G, trace, recorded)
    agents = {}
    for r in trace:
        if r.project == i and r.step in process.steps and r.agents is not None:
            agents.setdefault(G.steps[r.step].job, set()).update(r.agents)
    ran = lambda a: [s for s in recorded if any(r.project == i and r.step == s and r.agents and a in r.agents
                                                for r in trace)]
    gains = {a: gained(a, ran(a), i, trace, floors, selections, mu) for names in agents.values() for a in names}
    ordered = add_job_orders(process, G, order, holders)
    before = lambda v: [u for u, w in ordered.precedence if w == v]
    ready = sorted(v for v in process.steps if v not in K and all(u in K for u in before(v)))
    done = len(K) == len(process.steps)
    windows = G.windows or {}
    outside = {}                                         # records made outside a time window the step requires
    for rec in trace:
        if (rec.project == i and rec.step in process.steps and rec.time is not None
                and not in_window(rec.time, G.steps[rec.step], windows)):
            outside.setdefault(rec.step, []).append(rec.time)

    arrived, accumulated, value = {}, {}, {}
    for m in G.metrics:
        measured = [s for s in process.steps if G.metrics[m].steps is None or s in G.metrics[m].steps]
        if m not in operators:                           # its value once every step it is measured at has a
            if G.metrics[m].kind == "numerical" and measured and all(     # record
                    s in recorded and m in recorded[s] for s in measured):
                value[m] = sum(recorded[s][m] for s in measured)
            continue
        ops = operators[m]
        path = along(process, G, ops, order, holders)    # a job's order only where it carries the value (time)
        into = lambda v: [u for u, w in path.precedence if w == v]
        def of_product(e, m=m):
            """y_m(e): the product's record at the step delivering it, its formula where it has none."""
            y = None if e.src is OUTSIDE else recorded_value(trace, e.src, i, m, product=e.product)
            return product_value(e, m, i, selections, mu) if y is None else y
        products = product_values(process, G, m, ops, of_product)
        here = {OUTSIDE: ops.extend_identity}
        arrived[m], accumulated[m] = {}, {}
        for v in ordering(path, order):
            if not all(u in here for u in into(v)):
                continue                                 # waits on a step not yet executed
            if v in recorded and m in recorded[v]:
                arrived[m][v] = arriving(v, path, here, products, ops)
                here[v] = accumulated[m][v] = ops.extend(arrived[m][v], recorded[v][m])
            elif v in recorded and v not in measured:    # (2026-12-23) done, outside the metric's steps: adds
                here[v] = arrived[m][v] = arriving(v, path, here, products, ops)     # nothing, passes it on
            elif v in ready or (v in K and v not in recorded):    # complete with no records of its own: when
                arrived[m][v] = arriving(v, path, here, products, ops)               # its inputs arrived
        if done and all(s in here for s in process.steps):
            merged = ops.merge_identity
            for u, y in into_star(process.steps, products, ops):    # X_m(star)
                merged = ops.merge(merged, ops.extend(here[u], y))
            value[m] = merged
    return Delivery(recorded, agents, gains, ready, arrived, accumulated, value, done, sorted(K), outside)


def completed(i, process, G, trace, recorded):
    """K_t, the steps of project i complete: a step whose outputs are recorded, or whose soonest outputs that
       depend on them are, a step after it being complete. An output is recorded by a record naming its
       product at the step; where the trace records no product of a step, its own records stand in for them
       (see implementation.records.stands_in). recorded gives the steps with records of their own (see
       delivery)."""
    made = {(r.step, r.product) for r in trace if r.project == i and r.product is not None}
    found = set()
    for s in process.steps:
        out = {e.product for e in G.arcs if e.src == s}
        if (out and out <= {p for u, p in made if u == s}) or stands_in(s, recorded, made):
            found.add(s)
    grew = True
    while grew:                                          # a step before a complete one is complete
        before = {u for u, v in process.precedence if v in found and u not in found}
        grew = bool(before)
        found |= before
    return found


# --------------------------------------------------------------------------------------------------


def products_recorded(trace, memo):
    """The (step, product) pairs with records in the trace, read once a memo."""
    held = memo.get(("products recorded",))
    if held is None or held[0] is not trace:
        held = memo[("products recorded",)] = (trace, frozenset((r.step, r.product) for r in trace
                                                                if r.product is not None))
    return held[1]


_dependence = lambda d: () if d is None else tuple(d) if type(d) in (tuple, list) else (d,)   # metrics depended on
