"""WAHIS's outbreaks: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting wahis-...)."""


def context():
    """The saved runs with the month and without, on the outbreaks every run forecast."""
    from simulation.prospecting import common
    common("wahis", {"none": "evaluation-days-nocontext.json", "month": "evaluation-days.json"})


def contexts():
    """Load as context, and the last 180 days (simulation.contexting)."""
    from simulation.contexting import explore
    explore("wahis", "days", "days", 300, "evaluation-days-nocontext.json", ["load"], days=180)


def measures(n=500):
    """Why the whole outbreak forecasts better than its steps once the past is long (simulation.window, leave-one-out:
       the baseline 25% against the model's 33%). The baseline matches each outbreak on its selection's nodes, the
       measures among them (culling, disposal, zoning, ...), which are decided as the outbreak goes; the model's one
       timed step, its resolution, reads the outbreak's own descriptors only, the measures' steps carrying no time. Each
       outbreak forecast from every other (leave-one-out, n evenly spaced), contexts off, three ways on the same
       outbreaks: the model; the baseline as it is; the baseline on the outbreak node alone, what is known when the
       outbreak is found. If the baseline's lead goes with the measures, it was reading what was decided later."""
    import contextlib
    import business
    import preparation
    from simulation import evaluation
    from simulation.window import others
    from simulation.prospecting import pct, two

    @contextlib.contextmanager
    def found_only():
        """The baseline's information (evaluation.whole) cut to the selection's roots, the outbreak node."""
        full = evaluation.whole

        def at_start(selection, uses=None, combine=None):
            roots = set(selection.roots)
            kept = type(selection)(selection.roots, {k: x for k, x in selection.instances.items() if k in roots})
            return full(kept, uses, combine)
        evaluation.whole = at_start
        try:
            yield
        finally:
            evaluation.whole = full

    M = business.load_model("wahis")
    kept = preparation.projects(M, preparation.settings("wahis"))
    ids = [kept[k * len(kept) // n] for k in range(min(n, len(kept)))]
    with others(ids):
        as_is = evaluation.evaluation("wahis", metric="days", contexts=False, cap=None)
        with found_only():
            found = evaluation.evaluation("wahis", metric="days", contexts=False, cap=None)
    at_found = {p["project"]: p["baseline"] for p in found["projects"]}
    rows = [{"project": p["project"], "actual": p["actual"], "model": p["model"], "baseline": p["baseline"],
             "found": at_found.get(p["project"], {})} for p in as_is["projects"]]
    shared = [r for r in rows if all(r[k].get(0.5) is not None for k in ("model", "baseline", "found"))]
    print(f"wahis days, leave-one-out: {len(rows)} outbreaks, {len(shared)} forecast all three ways; typical error "
          f"(share over at r 0.8)")
    for k, label in (("model", "the model"), ("baseline", "the baseline, every node"),
                     ("found", "the baseline, the outbreak node alone")):
        none = {r: None for r in evaluation.RS}             # one side scored alone
        s = evaluation.scores([{**r, "model": r[k], "baseline": none} for r in shared], evaluation.RS)
        print(f"  {label}: {pct(s['typical']['model'])} ({two(s['summary'][0.8]['model'])})")
