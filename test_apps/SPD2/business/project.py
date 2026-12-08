"""A project, Project_i = (T-hat, {(C(j), a_j)}, tau_i): its selection, its jobs' contracts each with the
   agent a_j it binds, bottom until one takes it, and its records. Derived from these: the offer, its
   steps' forecasts, its contracts C(j) offered to Elig(j) and its own value for each metric, at any time t
   during execution; and the delivery, its records accumulated. Built on both the structure (the
   project's process G_T-hat) and the analysis (forecasts, accumulation, eligibility)."""

import random
from dataclasses import dataclass

from business.analysis.accumulation import (accumulate, add_job_orders, along, arriving, ordering,
                                            product_values, total)
from business.analysis.experience import eligible, executed, gained
from business.analysis.forecasting import (CONTEXTS, distribution, in_context, level, overrun, percentile,
                                           product_value, recorded_value)
from business.structure.process import OUTSIDE
from business.structure.derivation import ProjectProcess, derive, inputs, job_steps, outputs, reaches
from business.structure.specification import with_derived


@dataclass
class Contract:
    """C(j) = (in(j), out(j), F(j), phi(j)): the unit offered for self-selection, a job within the
       project's process."""
    job: str                                     # j
    inputs: list                                 # in(j), the products it draws
    outputs: list                                # out(j), the products it supplies
    forecasts: dict                              # phi(j), {metric name: forecast value}
    functions: frozenset = frozenset()           # F(j), the tool functions its steps require (2026-12-07)


@dataclass
class Binding:
    """(C(j), a_j): a contract and the agent it binds, the one that self-selected it from Elig(j); a_j is
       None, bottom, while the contract is offered and not yet taken. Its forecasts phi(j) stand as agreed
       until the contract is re-issued (see reissue), and it binds its holder until every step of the job is
       complete (see fulfilled). Was Taken before 2026-12-07."""
    contract: Contract                           # C(j)
    agent: str | None                            # a_j, in Elig(j); None until one takes it


@dataclass
class Project:
    """Project_i = (T-hat, {(C(j), a_j)}, tau_i): a project as the model holds it, its selection, its jobs'
       contracts each with the agent it binds, and its records in the trace. Each part grows during
       execution: the selection extends to T-hat_t, contracts are taken and re-issued, and records
       accumulate. Everything else, its process, forecasts and value, is derived from these (see Offer,
       Delivery) (2026-12-07)."""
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
       t, K_t. Read it for the forecast, the records included; read Delivery for what has happened. Was
       Project before 2026-12-07, when Project became the paper's triple."""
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


@dataclass
class Delivery:
    """A project as far as it has been executed: the recorded values, y_m(s, i), at each step complete,
       K_t, a step complete once its records are committed, any metric not recorded then left unrecorded;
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
                                                 # (2026-12-07)


# --------------------------------------------------------------------------------------------------


CONTEXT_K = 20                                   # a context's records, h projects of them, weighted h / (h + K)
                                                 # against the wider context's: how the parts of a context are
                                                 # weighted, an open choice the paper leaves to an implementation


def contract(j, project, G, own, r, operators=None, products=None, order=None, complete=frozenset()):
    """C(j) = (in(j), out(j), F(j), phi(j)) for job j in the project, phi(j) read at Q_r, or Q_1-r where
       more is better (see level).

       own        y_m(s) with the agents in Elig(j) as context (see eligible_samples), each metric's
                  samples at each of the project's steps, {metric: {step: samples}}
       operators  the Operators of each metric accumulated along paths, {metric: Operators}; any other
                  metric is totalled over the job's steps, X_m(S_j)
       products   y_m(e) for each path metric, by the pair of steps each product joins, {metric: {(u, v):
                  [values]}} (see product_values)
       order      one ordering of the project's steps, from which each job's order is assumed (see
                  ordering)
       complete   the steps complete, K_t: a contract offered or re-issued during execution covers only the
                  job's steps not yet complete, those complete staying with the agent that executed them
                  (2026-12-07)

       Each forecast is the distribution accumulated over S_j, sample by sample, a percentile of the sum
       rather than a sum of the steps' percentiles. A metric accumulated along paths runs over those steps
       alone, so that its time is the job's own duration, not including any wait for its inputs. F(j) is
       the union of F(s) over S_j."""
    S_j = job_steps(j, project, G) - set(complete)
    forecasts = {m: percentile(runs, level(r, G.metrics[m].better))
                 for m, runs in job_distribution(j, project, G, own, operators, products, order, complete).items()}
    functions = frozenset().union(*(G.steps[s].functions for s in S_j))
    return Contract(j, inputs(j, project, G), outputs(j, project, G), forecasts, functions)


def job_distribution(j, project, G, own, operators=None, products=None, order=None, complete=frozenset()):
    """The distribution behind phi(j), sample by sample, {metric: samples}: each metric accumulated over the
       job's steps not yet complete, its total X_m(S_j), or, for a metric accumulated along paths, along those
       steps alone (see contract)."""
    operators, products = operators or {}, products or {}
    S_j = job_steps(j, project, G) - set(complete)
    found = {}
    for m, samples in own.items():
        if not any(s in samples for s in S_j):
            continue                                     # measured at none of the job's steps
        if m not in operators:
            found[m] = total(samples, S_j)
            continue
        ops = operators[m]
        ordered = along(project, G, ops, order)
        alone = ProjectProcess(S_j, {(u, v) for u, v in ordered.precedence if u in S_j and v in S_j})
        within = {(u, v): y for (u, v), y in products.get(m, {}).items() if u in S_j and v in S_j}
        X, _ = accumulate(alone, {s: samples[s] for s in S_j}, within, ops)
        runs = [ops.merge_identity] * len(next(iter(X.values())))
        for s in S_j:
            runs = [ops.merge(a, b) for a, b in zip(runs, X[s])]
        found[m] = runs
    return found


def matching(s, context, i, trace, memo, m=None):
    """The number of past projects, other than i, with records at step s matching context, of metric m where
       given, read once a memo for each context function."""
    key = ("matching", s, context, m)
    found = memo.get(key)
    if found is None:
        found = memo[key] = {rec.project for rec in trace
                             if rec.step == s and (m is None or rec.metric == m) and context(rec)}
    return len(found - {i})


def in_context_or_wider(s, m, i, trace, selections, mu, T, context, least, memo, **options):
    """y_m(s) in context, drawing on the wider context, the empty one, where fewer than least past projects
       have records of m at the step matching it, or where none matches the project's categories: the
       fallback, so a context leaves no project without the forecast the wider one gives, nor forecasts on a
       handful of records (2026-12-07; before, a test's hook, and the model gave no forecast where the context
       matched nothing)."""
    if context is not None and least > 1 and matching(s, context, i, trace, memo, m) < least:
        context = None
    samples = distribution(s, m, i, trace, selections, mu, T, context, memo=memo, **options)
    if samples is None and context is not None:
        samples = distribution(s, m, i, trace, selections, mu, T, None, memo=memo, **options)
    return samples


def agents_at(s, trace, memo):
    """The agents the records at step s name, each with the projects naming it there, {agent: {project}},
       read once a memo (business.analysis.experience.executed)."""
    return executed(s, trace, memo)


def weighted(s, m, everyone, context, h, i, trace, selections, mu, T, memo, k=CONTEXT_K, seed="", **options):
    """y_m(s) in a context drawing on a wider one, weighted by what its records tell: the step's forecast from
       the records matching context mixed with everyone, the wider context's samples, at the narrower one's
       share h / (h + k), h its past projects with records at the step; the wider alone where it has none.
       context must be the same function from call to call for the memo to keep its records once (see
       context_of). How the parts of a context are weighted is an implementation's choice (2026-12-07)."""
    if not h:
        return everyone
    narrow = distribution(s, m, i, trace, selections, mu, T, context, memo=memo, **options)
    return mix(narrow, everyone, h, k, f"weighted|{seed}|{s}|{m}")


def mix(narrow, wide, h, k=CONTEXT_K, seed=""):
    """A narrower context's samples drawn on at its share h / (h + k), the wider context's otherwise, sample by
       sample: the weighting of a context's parts by what its records tell, h its past projects. The wider
       alone where the narrower has no forecast or no records."""
    if narrow is None or not h:
        return wide
    w = h / (h + k)
    rng = random.Random(seed)
    return [a if rng.random() < w else b for a, b in zip(narrow, wide)]


def context_of(memo, name, test, step_context=None):
    """A context as one function per name and step context, kept in the memo so its records are read once:
       test(record) joined with the step's own context c, any time context once it is ready."""
    key = ("context", name, step_context)
    if key not in memo:
        memo[key] = lambda rec, t=test, c=step_context: t(rec) and (c is None or c(rec))
    return memo[key]


def agent_samples(s, m, a, everyone, i, trace, selections, mu, T, step_context, memo, k=CONTEXT_K, **options):
    """y_m(s) with agent a as context: its own records at the step mixed with everyone's at its share
       h / (h + k), h its past projects there (see weighted). The forecast an implementation reads for a
       named agent: its performance for a criterion, or the trace's ranking of the agents eligible for a
       job (2026-12-07)."""
    h = len(agents_at(s, trace, memo).get(a, set()) - {i})
    context = context_of(memo, ("agent", a), lambda rec, a=a: bool(rec.agents and a in rec.agents), step_context)
    return weighted(s, m, everyone, context, h, i, trace, selections, mu, T, memo, k, f"agent {a}", **options)


def eligible_samples(s, m, everyone, elig, i, trace, selections, mu, T, step_context, memo, **options):
    """y_m(s) with the agents in Elig(j) as context, since one of them will do the work: the step's forecast
       from the records naming an eligible agent, drawing on everyone's where they are few (see weighted);
       everyone's alone where every agent recorded at the step is eligible, the two then the same
       (2026-12-07). step_context is the step's own context c, any time context once it is ready, which the
       eligible context joins."""
    named = agents_at(s, trace, memo)
    if not elig or set(named) <= set(elig):
        return everyone
    h = len(set().union(*(named.get(a, set()) for a in elig)) - {i})
    e = frozenset(elig)
    context = context_of(memo, ("eligible", e), lambda rec, e=e: bool(rec.agents and rec.agents & e), step_context)
    return weighted(s, m, everyone, context, h, i, trace, selections, mu, T, memo, seed="eligible", **options)


def material_minimum(w, s, i, selections, mu, T):
    """The minimum quantity of material w step s requires in project i: the sum, over the instances that
       necessitate s and whose node may require w, of the descriptor the node names as its minimum; zero
       where none is named, as for a drug titrated to response. A material's quantity is forecast whole,
       conditioned on this minimum (a descriptor of its node, so in D(s, i)), and a quantity below it is a
       tell (2026-12-07)."""
    total_ = 0
    for x in selections[i].instances.values():
        name = T.nodes[x.node].materials.get(w) if s in mu.steps[x.node] else None
        if name is not None and isinstance(x.values.get(name), (int, float)):
            total_ += x.values[name]
    return total_


def material_distribution(w, s, m, i, trace, selections, mu, T, context=None, **options):
    """y_m,w(s): metric m of material w used at step s in project i, forecast as a step's metric is, from
       the records at s naming w, conditioned on the step's descriptors, its minimum among them (see
       material_minimum)."""
    naming = lambda rec: bool(rec.materials and w in rec.materials) and (context is None or context(rec))
    return distribution(s, m, i, trace, selections, mu, T, naming, **options)


def project(i, r, T, G, mu, selections, agents, trace, floors=None, credited=None, given=None,
            operators=None, order=None, uses=None, combine=None, memo=None, contexts=None, ready=None,
            holders=None, committed=None, step_contexts=None, least=1, weigh=None):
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
                  its forecasts at t, X_m^t, the mechanism that forecasts the project controlling it
                  (2026-12-07); a metric not recorded at a complete step keeps its distribution
       step_contexts  further contexts read from the trace at each step, {step: context(record)}, such as
                  the load on the step or the agent's day, each joining the step's time context; one
                  function per context and step from call to call, so the memo keeps its records (see
                  context_of) (2026-12-07)
       least      where fewer than least past projects match a step's context, its time context or a
                  further one, the wider context's forecast is taken in its place, the fallback; 1, the
                  context's alone wherever it has any; either way the wider one's where it matches none (see
                  in_context_or_wider)
       weigh      where given, k: each step context is weighted against the wider one at h / (h + k), h
                  its past projects at the step (see weighted), in place of filtering with the fallback

       A metric is offered only where every step of the project it is measured at has a forecast for
       it, since its contracts and the project's own value need them all. A metric that depends on
       another is read at the other's value at the step: the value recorded there in project i, or else
       the median of its forecast, until one is chosen. Each forecast is read at Q_r, or Q_1-r where
       more is better (see level)."""
    floors, credited, given, operators = floors or {}, credited or {}, given or {}, operators or {}
    uses, combine, contexts, ready = uses or {}, combine or {}, contexts or {}, ready or {}
    committed = committed or {}
    derived = with_derived(selections[i], T)             # derived descriptors' values, where a new selection
    if derived is not selections[i]:                     # leaves them unbound
        selections = {**selections, i: derived}
    process = derive(selections[i], mu, G)
    context = {s: in_context(name, CONTEXTS[name](ready[s])) for s, name in contexts.items()
               if s in process.steps and ready.get(s)}

    own = {}
    memo = {} if memo is None else memo                  # past projects' descriptors, read once for all metrics
    mine = None                                          # the project's own records, read once where needed

    def chosen(depends, s):
        nonlocal mine
        if depends is None:
            return None
        if mine is None:
            mine = [r for r in trace if r.project == i]
        y = recorded_value(mine, s, i, depends)
        if y is None and s in own.get(depends, {}):
            y = percentile(own[depends][s], 0.5)
        return y

    # A metric others depend on is forecast before them
    for m, metric in sorted(G.metrics.items(), key=lambda kv: kv[1].depends is not None):
        if metric.kind != "numerical":
            continue                                     # see NOTES: categorical metrics
        steps = [s for s in process.steps if metric.steps is None or s in metric.steps]
        options = lambda s: dict(uses=uses.get(m), combine=combine.get(m), given=given.get((s, m)),
                                 depends=metric.depends, at=chosen(metric.depends, s))
        samples = {s: in_context_or_wider(s, m, i, trace, selections, mu, T, context.get(s), least, memo,
                                          **options(s))
                   for s in steps}
        for s, extra in (step_contexts or {}).items():  # a further context at the step, filtered or weighted
            if s not in samples or samples[s] is None:
                continue
            joined = context_of(memo, ("step", s, extra), extra, context.get(s))
            h = matching(s, joined, i, trace, memo, m)
            if weigh is not None:
                samples[s] = weighted(s, m, samples[s], joined, h, i, trace, selections, mu, T, memo, weigh,
                                      f"step {s}", **options(s))
            elif h >= least:
                narrow = distribution(s, m, i, trace, selections, mu, T, joined, memo=memo, **options(s))
                samples[s] = narrow if narrow is not None else samples[s]
        if samples and all(x is not None for x in samples.values()):
            own[m] = samples

    jobs = {G.steps[s].job for s in process.steps}
    elig = {j: eligible(j, process, i, G, agents, trace, floors, credited, selections, mu, memo) for j in jobs}
    # phi(j)'s forecasts: each step's with the agents in Elig(j) as context, drawing on everyone's where
    # their records are few (see eligible_samples)
    for_contract = {m: {s: eligible_samples(s, m, samples, elig[G.steps[s].job], i, trace, selections, mu, T,
                                            context.get(s), memo, uses=uses.get(m), combine=combine.get(m),
                                            given=given.get((s, m)), depends=G.metrics[m].depends,
                                            at=chosen(G.metrics[m].depends, s))
                        for s, samples in steps.items()}
                    for m, steps in own.items()}

    forecast_own = {m: dict(steps) for m, steps in own.items()}      # each step's forecast, before any record
    for s, values in committed.items():                              # y_m^t(s): a committed step's record
        for m, y in values.items():
            if m in own and s in own[m] and isinstance(y, (int, float)):
                own[m][s] = [y] * len(own[m][s])

    products = {m: product_values(process, G, m, operators[m],
                                  lambda e, m=m: product_value(e, m, i, selections, mu))
                for m in own if m in operators}

    # A_T-hat, the project's products: those its steps make and those from outside that reach them, each with
    # its value y_m(e) where it has one, summed into the total X_m(N_T-hat, A_T-hat) (2026-12-07)
    arcs = [e for e in G.arcs if e.formulas and (e.src in process.steps or (
        e.src is OUTSIDE and any(reaches(e, v, process.steps, G) for v in process.steps)))]
    of_products = {m: sum(v for e in arcs if (v := product_value(e, m, i, selections, mu)) is not None)
                   for m in own}

    # the steps' values summed, sample by sample, with the products' values
    summed = {m: [y + of_products[m] for y in total(own[m], process.steps)] for m in own}
    runs = dict(summed)                                              # the project's value, sample by sample
    for m in own:
        if m in operators:
            ordered = along(process, G, operators[m], order, holders)
            runs[m] = accumulate(ordered, own[m], products[m], operators[m], order)[1]
    at = {m: level(r, G.metrics[m].better) for m in own}
    js = {j: job_distribution(j, process, G, for_contract, operators, products, order, set(committed)) for j in jobs}
    totals = {m: percentile(summed[m], at[m]) for m in own}
    accumulated = {m: percentile(runs[m], at[m]) for m in own if m in operators}
    return Offer(
        process=process,
        forecasts={s: {m: percentile(forecast_own[m][s], at[m]) for m in own if s in own[m]}
                   for s in process.steps},
        contracts={j: Contract(j, inputs(j, process, G), outputs(j, process, G),
                               {m: percentile(runs_, level(r, G.metrics[m].better)) for m, runs_ in js[j].items()},
                               frozenset().union(*(G.steps[s].functions for s in job_steps(j, process, G)
                                                   - set(committed))))
                   for j in jobs},
        job_samples=js,
        eligible=elig,
        total=totals,
        accumulated=accumulated,
        value={**totals, **accumulated},
        median={s: {m: percentile(forecast_own[m][s], 0.5) for m in own if s in own[m]} for s in process.steps},
        median_value={m: percentile(runs[m], 0.5) for m in own},
        samples=runs,
        step_samples={s: {m: forecast_own[m][s] for m in own if s in own[m]} for s in process.steps},
    )


def deviations(offered, recorded, r, G):
    """The complete steps that deviate: each step's numerical metrics whose recorded value y_m(s, i) lies
       beyond forecast(s, m, r, c), above it, or below it where more is better, {step: [metric]}. About a
       share 1 - r of well-forecast steps deviate by design, so deviation is better read at the job or
       project level. offered is an Offer, recorded a Delivery's recorded values (2026-12-07)."""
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


def take(j, agent, offered):
    """(C(j), a_j): C(j) taken by the agent that self-selects it, becoming binding on it, its forecasts
       standing as agreed. The contract is offered only to the agents in Elig(j), so any other raises
       ValueError."""
    if agent not in offered.eligible.get(j, set()):
        raise ValueError(f"{agent!r} is not eligible for job {j!r}")
    return Binding(offered.contracts[j], agent)


def extends(j, before, after, mu, G):
    """Whether an extension from selection before, T-hat, to after, T-hat', touches job j: it adds steps to
       the job, or an instance of a node that maps to the job's steps, adding its descriptor values there,
       or changes the job's inputs or outputs, so the contract must be re-issued (2026-12-07)."""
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
       stands as agreed, binding on its holder until every step of the job is complete (2026-12-07; before,
       re-issued, phi(j) recomputed, at every offer). With no selections given, it is re-issued."""
    if before is not None and not extends(j, before, after, mu, G):
        return Binding(Contract(j, offered.contracts[j].inputs, offered.contracts[j].outputs,
                              held.contract.forecasts, offered.contracts[j].functions), held.agent)
    return take(j, held.agent, offered) if held.agent in offered.eligible.get(j, set()) else None


def fulfilled(j, process, recorded, G):
    """Whether job j's contract is fulfilled: every step of the job in the project is complete, its records
       committed, so it no longer binds its holder."""
    return all(s in recorded for s in job_steps(j, process, G))


def holding(i, selection, taken, trace):
    """Project_i = (T-hat, {(C(j), a_j)}, tau_i), from the selection, the contracts by job, each a Binding (its
       agent None where not yet taken), and the trace, of which the project's records are kept."""
    return Project(i, selection, dict(taken), [r for r in trace if r.project == i])


def delivery(i, process, G, mu, selections, trace, operators=None, order=None, floors=None, holders=None):
    """Project i's Delivery, as far as it has been executed: its records y_m(s, i) at each step complete,
       combined for each metric, the agents they name at each job's steps and the exposure each gained
       there, the steps ready next, and the metrics accumulated along paths, as the forecasts are, over
       the recorded values instead of samples.

       A step is complete once it has records, K_t, and ready once every step before it in G_T-hat^J is,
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
    agents = {}
    for r in trace:
        if r.project == i and r.step in process.steps and r.agents is not None:
            agents.setdefault(G.steps[r.step].job, set()).update(r.agents)
    ran = lambda a: [s for s in recorded if any(r.project == i and r.step == s and r.agents and a in r.agents
                                                for r in trace)]
    gains = {a: gained(a, ran(a), i, trace, floors, selections, mu) for names in agents.values() for a in names}
    ordered = add_job_orders(process, G, order, holders)
    before = lambda v: [u for u, w in ordered.precedence if w == v]
    ready = sorted(v for v in process.steps if v not in recorded and all(u in recorded for u in before(v)))
    done = len(recorded) == len(process.steps)

    arrived, accumulated, value = {}, {}, {}
    for m in G.metrics:
        measured = [s for s in process.steps if G.metrics[m].steps is None or s in G.metrics[m].steps]
        if m not in operators:                           # its value once every step it is measured at has a
            if G.metrics[m].kind == "numerical" and measured and all(     # record (2026-12-07; before, only
                    s in recorded and m in recorded[s] for s in measured):  # where every step was measured)
                value[m] = sum(recorded[s][m] for s in measured)
            continue
        ops = operators[m]
        path = along(process, G, ops, order, holders)    # a job's order only where it carries the value (time)
        into = lambda v: [u for u, w in path.precedence if w == v]
        products = product_values(process, G, m, ops, lambda e, m=m: product_value(e, m, i, selections, mu))
        here = {OUTSIDE: ops.extend_identity}
        arrived[m], accumulated[m] = {}, {}
        for v in ordering(path, order):
            if not all(u in here for u in into(v)):
                continue                                 # waits on a step not yet executed
            if v in recorded and m in recorded[v]:
                arrived[m][v] = arriving(v, path, here, products, ops)
                here[v] = accumulated[m][v] = ops.extend(arrived[m][v], recorded[v][m])
            elif v in ready:
                arrived[m][v] = arriving(v, path, here, products, ops)
        if done and all(s in here for s in process.steps):
            merged = ops.merge_identity
            for (u, w), ys in products.items():
                if w is OUTSIDE:
                    for y in ys:
                        merged = ops.merge(merged, ops.extend(here[u], y))
            value[m] = merged
    return Delivery(recorded, agents, gains, ready, arrived, accumulated, value, done)
