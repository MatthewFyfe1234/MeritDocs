"""Imports the DSLIB construction dataset: one contractor's residential buildings in DSLIB (C2016-11 to C2016-34,
submitted together), from DSLIB's construction projects, and writes the model's JSON files.

The cut: the contractor's whole submission: four single houses built whole (C2016-11 to 14), the structural work of
a fifth (C2016-15), the finishing works of eleven houses of one estate (C2016-16 to 26), 24 activities in every
estate house, and an apartment building in eight work packages (C2016-27 to 34: its foundations, three of structural
work and four of finishing works, as DSLIB names them), taken as C2016-15 is. DSLIB grades their project and tracking
data green for authenticity. The estate's durations ran to plan, in fixed five-day slots; every project's costs were
tracked and deviate, so cost is the metric forecast. Until 2026-12-02 the apartment building was left out, as its
activities were thought not to repeat; they repeat block by block and floor by floor, and land on the houses' steps.

Each project is on one shared master process: a step per kind of activity, in its trade's job. The estate's
activities are the steps; the single houses' finishing activities are taken as the estate's by SYNONYMS, and their
structural activities as their phase's one step (PHASES). A project selects the specification's nodes whose steps
its schedule holds (SPECIFICATION), so an estate house derives the finishing, a single house the structure and the
finishing, the structural work the structure alone. The arcs are the schedules' own links, those running backwards
against SEQUENCE left out. What is known before the work starts is bound on its selection: its planned cost; what
kind of job it is, the specification's nodes say. No resources are recorded: the trades do the work, unnamed.

Usage:
    py -m importers.import_dslib fetch          fetch DSLIB's release (shared with dslib-it)
    py -m importers.import_dslib_construction   (re)import data/dslib-construction/ from it
"""

import re

from business import DATA
from importers.common import build, instance, record, records_as
from importers.import_dslib import hours, moment
from importers.xlsx import workbook

DATASET_ID = "dslib-construction"
RECORDS = records_as("start", "duration", None)        # dated at the activity's actual start; working hours
SOURCE = DATA / DATASET_ID / "source" / "Excel"
PROJECTS = [f"C2016-{n}" for n in range(11, 35)]
APARTMENTS = [f"C2016-{n}" for n in range(27, 35)]   # the apartment building's work packages; the rest houses


# Each activity as the schedules name it: (step id, name, job)
STEPS = {
    "f1 ventilatie": ("vent-1", "Ventilation, phase 1", "VE"), "f2 ventilatie": ("vent-2", "Ventilation, phase 2", "VE"),
    "afw ventilatie": ("vent-finish", "Ventilation, finishing", "VE"),
    "f1 san/cv": ("plumb-1", "Sanitary and heating, phase 1", "SH"),
    "f2 san/cv": ("plumb-2", "Sanitary and heating, phase 2", "SH"),
    "f3 san/cv": ("plumb-3", "Sanitary and heating, phase 3", "SH"),
    "afw san/cv": ("plumb-finish", "Sanitary and heating, finishing", "SH"),
    "vloerverwarming": ("underfloor", "Underfloor heating", "SH"),
    "f1 elektr": ("elec-1", "Electrics, phase 1", "EL"), "f2 elektr": ("elec-2", "Electrics, phase 2", "EL"),
    "afw elektr": ("elec-finish", "Electrics, finishing", "EL"),
    "dakisolatie": ("roof-insulation", "Roof insulation", "PL"), "f1 pleister": ("plaster", "Plastering", "PL"),
    "afw pleister": ("plaster-finish", "Plastering, finishing", "PL"),
    "vloerisolatie": ("floor-insulation", "Floor insulation", "FL"), "chape": ("screed", "Screed", "FL"),
    "vloerwerken": ("flooring", "Flooring", "FL"), "afw vloer": ("floor-finish", "Flooring, finishing", "FL"),
    "opm binnenschr": ("joinery-survey", "Interior joinery, survey", "JO"),
    "binnenschrijnwerk": ("joinery", "Interior joinery", "JO"), "trappen": ("stairs", "Stairs", "JO"),
    "opm keuken": ("kitchen-survey", "Kitchen, survey", "KI"), "keuken": ("kitchen", "Kitchen", "KI"),
    "aansluiting water": ("water", "Water connection", "UT"),
    "openen e/g/w": ("utilities", "Opening electricity, gas and water", "UT"),
}
STEPS.update({
    # the single houses' own work, the estate's houses arriving with their structure built
    "voorbereiding": ("preparation", "Preparation", "ST"), "funderingen": ("foundations", "Foundations", "ST"),
    "ruwbouw": ("shell", "Shell", "ST"), "dakwerken": ("roof", "Roof", "RO"),
    "buitenschrijnwerk": ("exterior-joinery", "Exterior joinery", "EJ"),
    "omgevingswerken": ("site", "Site works", "SI"), "schilderwerken": ("painting", "Painting", "PA"),
    "voorbereiding technieken": ("services-prep", "Services preparation", "SH"),
    "luchtdichten": ("airtightness", "Airtightness", "PL"), "zonne-energie": ("solar", "Solar", "EL"),
    "karweien": ("odd-jobs", "Odd jobs", "ST"),
})
JOBS = {"ST": "Builder", "RO": "Roofing", "EJ": "Exterior joinery", "SI": "Site works", "PA": "Painting",
        "VE": "Ventilation", "SH": "Sanitary and heating", "EL": "Electrics", "PL": "Plastering",
        "FL": "Floors", "JO": "Joinery", "KI": "Kitchen", "UT": "Utilities"}

# The single houses' activities, each taken as one of the estate's (judged from the names and phases: a house's
# rough-in, "leidingen", as phase 1, the estate's phases 2 and 3 left to it), or as a step of the houses' own;
# a structural phase's activities as its one step, several records at it. Spelling variants are taken together.
SYNONYMS = {
    "binnendeuren/uitbekleding": "binnenschrijnwerk", "binnendeuren/uitbekledingen": "binnenschrijnwerk",
    "buisbek/zoldluik/platen zold/stijl": "binnenschrijnwerk", "karwei binnenschrijnwerk": "binnenschrijnwerk",
    "chapes": "chape", "chapes/uitvullingen": "chape", "keuken (laminaat, kasten)": "keuken",
    "plakwerken": "f1 pleister", "voorbereiding+gyplat": "f1 pleister", "tegelwerken": "vloerwerken",
    "trap": "trappen", "luchtdichten": "luchtdichten", "karweiploeg": "karweien", "karweien": "karweien",
    "afwerken cv/wp": "afw san/cv", "afwerken sanitair": "afw san/cv", "bad en douche": "afw san/cv",
    "bad &amp; douche": "afw san/cv", "afwerken electro": "afw elektr", "verlichting": "afw elektr",
    "programmatie domotica": "afw elektr", "afwerken ventilatie": "afw ventilatie",
    "leidingen electro": "f1 elektr", "leidingen san/cv/wp": "f1 san/cv", "leidingen san/wp/cv": "f1 san/cv",
    "leidingen vent": "f1 ventilatie", "leidingen ventilatie": "f1 ventilatie",
    "leidingen vloerverwarming": "vloerverwarming", "diepsondering, bron en aansluiting": "aansluiting water",
    "betonplexplaten": "voorbereiding technieken", "uzl": "voorbereiding technieken",
    "slijpen technieken / boringen": "voorbereiding technieken", "slijpen technieken/boringen": "voorbereiding technieken",
    "pv panelen": "zonne-energie", "zonneboiler": "zonne-energie", "zonnepanelen": "zonne-energie",
    "schilderwerken": "schilderwerken", "rest": "karweien",
}
# The apartment building's activities (2026-12-02), each taken as one of the houses', matched in order after
# SYNONYMS, a unit's suffix ("0a", "1 b") dropped: the structural work's at its phase's step, as the single houses'
# are (the sewerage under the raft and the levelling concrete with the foundations); the finishing works' by trade,
# the light partitions and lowered ceilings with the plastering (as the houses' plasterboard is), the levelling fills
# with the screed, the tiles with the flooring, the soft floor covering as its finishing, the fitted furniture with
# the joinery, the cleaning with the odd jobs (as the houses' "rest" is)
APARTMENT = [
    (r"(betonnen|betonneren) paalkoppen.*|plaatsen riolering onder radier.*|fijnnivelleren en zuiverheidsbeton.*"
     r"|vlechten, storten, pollieren kelder vloerplaat.*", "funderingen"),
    (r"kelderwand.*|binnenwanden in beton.*|kolommen.*|balken/liggers.*|predallen \+ opstort.*|welfsels \+ opstort.*"
     r"|ontkisten kelder.*|uitvoeren van metselwerken kelder|wanden.*|afdek .*|dragend metselwerk.*|platen tpg.*",
     "ruwbouw"),
    (r"opkuis.*", "karweien"),
    (r"pleisterwerken (wanden|plafonds)|lichte scheidingswanden|verlaagde plafonds", "f1 pleister"),
    (r"gespoten pu isolai?t?i?e en uitvullingen", "vloerisolatie"),
    (r"vloer uitvullingen", "chape"),
    (r"plaatsen (keramische|keramsiche) tegels|plaatsen faience", "vloerwerken"),
    (r"zachte vloerbekleding", "afw vloer"),
    (r"binnenmeubilair", "binnenschrijnwerk"),
    (r"schilderwerken wanden en plafonds", "schilderwerken"),
]
# The structural phases, whose activities are each taken as the phase's one step; the apartment building's
# foundations package's two phases (2026-12-02), its demolition of the house on the plot and its sheet piling
# with the foundations
PHASES = {"voorbereiding": "voorbereiding", "funderingen": "funderingen", "ruwbouw": "ruwbouw",
          "dakwerken": "dakwerken", "buitenschrijnwerk": "buitenschrijnwerk", "omgevingswerken": "omgevingswerken",
          "voorbereidende werken": "voorbereiding", "afbraak, realisatie bouwput en beschoeiing": "funderingen"}
# What the client buys (2026-11-28): the house, its components beneath it, and beneath a component the systems or
# works that deliver part of it where a house takes or leaves them on their own (underfloor heating, solar panels,
# the surveys; the estate's services installed in more fixes than the single houses', the extra fixes a system of
# their own): (node, name, its steps, children). A node
# necessitates the same steps in every house selecting it; a house selects a node where any of its steps, or its
# children's, appear in its schedule. Each node carries the planned cost of each of its own steps, informing that
# step alone (Descriptor.steps), so the components need not split into a node per step to carry their plans (each
# step its own "<step>-work" node until 2026-11-28).
SPECIFICATION = ("building", "Residential building", [], [
    # the odd jobs a node of their own (2026-12-02): the apartment building's finishing packages end with cleaning,
    # taken as the odd jobs, which under the structure would bring a finishing package the structure's steps
    ("small-works", "Small works", ["odd-jobs"], []),
    # the structure's work, the stairs and the floor insulation each a node of their own (2026-12-02): the apartment
    # building's packages do one part of the structure each, and its finishing packages no stairs and not always the
    # floor insulation, so a node bringing all would bring a package steps it does not run
    ("structure", "Structure", [], [
        ("site-prepared", "Site preparation", ["preparation"], []),
        ("foundation", "Foundations", ["foundations"], []),
        ("shell-built", "Shell", ["shell"], []),
        ("service-openings", "Service openings", ["services-prep"], []),
    ]),
    ("envelope", "Envelope", ["roof", "exterior-joinery", "airtightness"], []),
    ("plot", "Plot", ["site"], []),
    ("ventilation", "Ventilation", ["vent-1", "vent-finish"], [
        ("ventilation-phased", "Installed in three fixes", ["vent-2"], []),
    ]),
    ("plumbing", "Sanitary and heating", ["plumb-1", "plumb-finish"], [
        ("plumbing-phased", "Installed in four fixes", ["plumb-2", "plumb-3"], []),
        ("underfloor-heating", "Underfloor heating", ["underfloor"], []),
    ]),
    ("electrics", "Electrics", ["elec-1", "elec-finish"], [
        ("electrics-phased", "Installed in three fixes", ["elec-2"], []),
        ("solar-panels", "Solar panels", ["solar"], []),
    ]),
    ("connections", "Utility connections", ["water"], [
        ("utilities-opened", "Utilities opened", ["utilities"], []),
    ]),
    ("walls", "Walls and ceilings", ["plaster"], [
        ("plaster-finished", "Plaster finishing", ["plaster-finish"], []),
        ("roof-insulation", "Roof insulation", ["roof-insulation"], []),
    ]),
    ("floors", "Floors", ["screed", "flooring"], [
        ("floor-insulated", "Floor insulation", ["floor-insulation"], []),
        ("floor-finished", "Floor finishing", ["floor-finish"], []),
    ]),
    ("joinery", "Interior joinery", ["joinery"], [
        ("staircase", "Stairs", ["stairs"], []),
        ("joinery-surveyed", "Joinery survey", ["joinery-survey"], []),
    ]),
    ("kitchen", "Kitchen", ["kitchen"], [
        ("kitchen-surveyed", "Kitchen survey", ["kitchen-survey"], []),
    ]),
    ("painting", "Painting", ["painting"], []),
])

# What each step makes, the product its arcs carry (named by its step, "Electrics, phase 1 done", until 2026-11-28)
PRODUCT = {"preparation": "Prepared site", "foundations": "Foundations", "shell": "Shell", "roof": "Roof",
           "exterior-joinery": "Enclosed house", "solar": "Solar panels", "services-prep": "Service openings",
           "vent-1": "Ventilation ducts", "plumb-1": "Pipework", "elec-1": "Wiring", "water": "Water connection",
           "roof-insulation": "Insulated roof", "plaster": "Plastered walls", "airtightness": "Airtight shell",
           "kitchen-survey": "Kitchen measurements", "plumb-2": "Pipework, second phase",
           "vent-2": "Ventilation, second phase", "floor-insulation": "Insulated floor",
           "underfloor": "Underfloor heating", "screed": "Screed", "joinery-survey": "Joinery measurements",
           "elec-2": "Wiring, second phase", "utilities": "Live utilities", "plumb-3": "Pipework, third phase",
           "flooring": "Floor covering", "stairs": "Stairs", "joinery": "Inner doors and joinery",
           "kitchen": "Fitted kitchen", "vent-finish": "Ventilation system", "elec-finish": "Electrical installation",
           "plumb-finish": "Sanitary and heating installation", "floor-finish": "Finished floors",
           "plaster-finish": "Finished plaster", "painting": "Painted surfaces", "odd-jobs": "Small works",
           "site": "Finished plot"}


def norm(name):
    return " ".join(str(name).lower().split())


def step_of(name, phase):
    """An activity's step id: its name's synonym (SYNONYMS, then APARTMENT), else its structural phase's (PHASES),
       else its own."""
    unit = re.sub(r" \d ?[ab]$", "", name)
    key = (SYNONYMS.get(name) or next((k for p, k in APARTMENT if re.fullmatch(p, unit)), None)
           or PHASES.get(phase) or (unit if unit in STEPS else name))
    if key not in STEPS:
        raise ValueError(f"no step for the activity {name!r} in the phase {phase!r}")
    return STEPS[key][0]


def read_house(code):
    """A house's activities, [{step, preds, start, hours, cost, planned, planned hours}], the actuals from the last tracking
       period, each with its step and the steps of the activities linked before it."""
    path = next(SOURCE.glob(f"{code}*.xlsx"))
    sheets, rows = workbook(path)
    schedule = [r for r in rows("Baseline Schedule")[2:] if r and r[0] is not None and r[2]]
    codes = [str(r[2]) for r in schedule]
    phase = {str(r[2]): norm(r[1]) for r in schedule if str(r[2]).count(".") == 1}
    step = {str(r[0]): step_of(norm(r[1]), phase.get(".".join(str(r[2]).split(".")[:2])))
            for r in schedule if not any(c.startswith(str(r[2]) + ".") for c in codes)}
    tracking = [s for s in sheets if s.startswith("Project Control") or re.fullmatch(r"TP\d+", s)][-1]
    actual = {str(r[0]): r for r in rows(tracking)[3:] if r and r[0] is not None}
    acts = []
    for r in schedule:
        if str(r[0]) not in step:
            continue                                     # a phase, not an activity
        a = actual.get(str(r[0]), [])
        cell = lambda k: a[k] if len(a) > k and a[k] not in (None, "None") else None
        acts.append({
            "step": step[str(r[0])],
            "preds": [step[m.group(1)] for m in re.finditer(r"(\d+)FS", str(r[3] or "")) if m.group(1) in step],
            "start": moment(cell(11)) if cell(11) else None,
            "hours": hours(cell(12)) if cell(12) else None,
            "cost": float(cell(18)) if cell(18) is not None else None,
            "planned": float(r[13] or 0),
            "planned hours": hours(r[7])})
    return acts


# The schedules' links between trades that pass no product (2026-11-30): a link stays where the later trade works on,
# or needs, the earlier one's product (the plaster covers the wiring), and goes where it only orders the work (the
# garden needs no electrics). Decided from the trades alone, before any forecast was read.
NOT_PASSED = {("elec-1", "water"), ("elec-finish", "odd-jobs"), ("elec-finish", "painting"),
              ("elec-finish", "plaster-finish"), ("elec-finish", "site"), ("flooring", "odd-jobs"),
              ("flooring", "vent-finish"), ("joinery", "kitchen"), ("kitchen-survey", "floor-insulation"),
              ("odd-jobs", "site"), ("painting", "odd-jobs"), ("plumb-2", "vent-2"), ("vent-finish", "floor-finish"),
              ("vent-finish", "plumb-finish"), ("water", "painting"), ("water", "site"),
              ("plaster", "screed"),                   # the wet trades' sequence: the screed abuts the plaster
              ("plumb-1", "elec-1"),                   # trade sequence only
              ("vent-finish", "plaster-finish")}       # finishing order only
# Kept, re-judged 2026-11-30 before any figure was read: the enclosed house is a product, the roof keeping the weather
# out and the windows and outer doors closing the openings, and the interior trades are worked in it, dry. So the
# roof passes the roof to the windows, which close a roofed shell, and the windows pass the enclosed house to
# services preparation, the first interior trade. The airtightness step seals the finished envelope after the
# plastering, so it makes no enclosure the interior trades need.
# What those steps are worked from instead (reasoned): the windows go into the shell's openings, services preparation
# drills through its walls, the floor insulation is laid on the slab, the first-fix cables and ducts run in the
# shell's walls and floors
PASSED = {("shell", "exterior-joinery"), ("shell", "services-prep"), ("foundations", "floor-insulation"),
          ("shell", "elec-1"), ("shell", "vent-1"),
          # and, re-judged 2026-11-30 (they were left fed by nothing): painting covers the plastered walls; the site
          # works (omgevingswerken, the drive, paths and garden, last in every house that runs them) are laid around
          # the built house; the water connection is made to it
          ("plaster", "painting"), ("shell", "site"), ("shell", "water"),
          # and (2026-11-30, the next pass): roof insulation insulates the roof; plastering and the floors are worked
          # in the enclosed house, dry (to the floors' first step, a skipped one passing it on down the trade)
          ("roof", "roof-insulation"), ("exterior-joinery", "plaster"), ("exterior-joinery", "floor-insulation")}
# Steps the house also comes into from outside: 11 of the 16 schedules begin after the structure, the shell and roof
# built outside the tracked work, so their first fixes, water connection and roof insulation are worked from a shell
# and roof no step of theirs makes
FROM_OUTSIDE = {"elec-1", "vent-1", "water", "roof-insulation"}
# Out of their trade's chain, passing nothing to its next step: the solar panels, mounted on the roof, are not what
# the first-fix wiring is worked from (2026-11-30; until then the electrics' chain put them ahead of it)
OFF_CHAIN = {"solar"}
# Delivered, so leaving the process whatever else they feed: the finished installations and the panels (2026-11-30;
# the electrics' finishing passed only to the sanitary finishing, so never left)
DELIVERED = {"elec-finish", "solar"}

# Every step in one order the schedules mostly agree with: the structure, then the finishing in the estate's
# order. A schedule's link backwards in it, which would make the process cyclic, is left out (counted).
SEQUENCE = ["preparation", "foundations", "shell", "roof", "exterior-joinery", "solar", "services-prep",
            "vent-1", "plumb-1", "elec-1", "water", "roof-insulation", "plaster", "airtightness", "kitchen-survey",
            "plumb-2", "vent-2", "floor-insulation", "underfloor", "screed", "joinery-survey", "elec-2", "utilities",
            "plumb-3", "flooring", "stairs", "joinery", "kitchen", "vent-finish", "elec-finish", "plumb-finish",
            "floor-finish", "plaster-finish", "painting", "odd-jobs", "site"]


def derive():
    """The steps in their trades' jobs: within a trade, each step passing its product to the next in SEQUENCE
       (data where the schedules link them, reasoned where they do not), a project's skipped step passing it on
       down the line; between trades, an arc for each link the schedules record (data) bar those passing no
       product (NOT_PASSED), and what those steps are worked from instead (PASSED, reasoned); into each step nothing
       feeds and out of each step that feeds nothing (reasoned). The specification as given, each house selecting
       the nodes whose steps its schedule holds; one record per activity tracked and metric."""
    houses = {code: read_house(code) for code in PROJECTS}
    ids = [s for s, _, _ in STEPS.values()]
    if sorted(SEQUENCE) != sorted(ids):
        raise ValueError("SEQUENCE must list every step once")
    rank = {s: k for k, s in enumerate(SEQUENCE)}
    found = {(p, a["step"]) for acts in houses.values() for a in acts for p in a["preds"] if p != a["step"]}
    links = {(u, v) for u, v in found if rank[u] < rank[v]}
    print(f"schedule links left out, backwards in SEQUENCE: {sorted(found - links)}")
    job = {s: j for s, _, j in STEPS.values()}
    chain = set()                                        # each trade's steps in turn
    for j in JOBS:
        order = [s for s in SEQUENCE if job[s] == j and s not in OFF_CHAIN]
        chain |= set(zip(order, order[1:]))
    skipped = {(u, v) for u, v in links if job[u] == job[v] and (u, v) not in chain}
    print(f"schedule links within a trade left out, jumping its next step: {sorted(skipped)}")
    unknown = (NOT_PASSED | PASSED) - {(u, v) for u in ids for v in ids}
    if unknown or NOT_PASSED - links:
        raise ValueError(f"NOT_PASSED and PASSED must name recorded links and steps: {sorted(unknown | (NOT_PASSED - links))}")
    joined = chain | {(u, v) for u, v in links if job[u] != job[v] and (u, v) not in NOT_PASSED} | PASSED
    fed = {v for _, v in joined}
    # a step that ends some house's work, none of the house's other steps joined after it, hands it over
    last = {s for acts in houses.values() for s in {a["step"] for a in acts}
            if not any(u == s and v in {a["step"] for a in acts} for u, v in joined)}
    name = {s: n for s, n, _ in STEPS.values()}
    if sorted(PRODUCT) != sorted(ids):
        raise ValueError("PRODUCT must name every step's product once")
    arcs = ([{"product": PRODUCT[u], "src": u, "tgt": v, "basis": "data" if (u, v) in links else "reasoned"}
             for u, v in sorted(joined)]
            + [{"product": "House to build", "src": None, "tgt": s, "basis": "reasoned"} for s in ids
               if s not in fed or s in FROM_OUTSIDE]
            + [{"product": PRODUCT[s], "src": s, "tgt": None, "basis": "reasoned"} for s in ids
               if s in last or s in DELIVERED])
    process = {"jobs": [{"id": j, "name": n} for j, n in JOBS.items()],
               "steps": [{"id": s, "name": n, "job": j} for s, n, j in STEPS.values()],
               "arcs": arcs,
               "metrics": [{"name": "cost", "kind": "numerical"}, {"name": "duration", "kind": "numerical"}]}

    plan_of = lambda s: f"planned cost, {s}"            # a step's planned cost, on the node bringing it
    hours_of = lambda s: f"planned duration, {s}"       # a step's planned working hours, likewise

    def spec(node):
        """A node, its steps and each one's planned cost and planned duration, informing that step alone; the
           building its totals and its kind, a house or the apartment building. The kind is for the transfer test
           only, kept out of the forecasts (dataset.json's uses): matching on it left the apartment building's
           foundations and finishing packages too few others to forecast from, and the nodes a package selects
           already tell the packages apart (2026-12-02). The planned durations are for the earned schedule test
           with the plan only (testing.sources.dslib_construction.prospecting), kept out of uses likewise (2026-12-02)."""
        id, n, steps, children = node
        own = ([{"name": plan_of(s), "kind": "numerical", "steps": [s]} for s in steps]
               + [{"name": hours_of(s), "kind": "numerical", "steps": [s]} for s in steps])
        return {"id": id, "name": n, "steps": list(steps),
                "descriptors": [{"name": "planned cost", "kind": "numerical"},
                                {"name": "planned duration", "kind": "numerical"},
                                {"name": "building", "kind": "categorical"}] if id == "building" else own,
                "children": [spec(c) for c in children]}

    def selected(code, planned, hours, node, values=None):
        """The node's instance where any of its steps or its children's are in the house's schedule, each of its
           steps' planned cost and duration bound (0 for one the schedule lacks, counted in short)."""
        id, _, steps, children = node
        kids = [k for c in children if (k := selected(code, planned, hours, c))]
        if values is None and not kids and not any(s in planned for s in steps):
            return None
        for s in steps:
            if s not in planned:
                short.append((code, s))
        return instance(code, id, values if values is not None else
                        {**{plan_of(s): round(planned.get(s, 0), 2) for s in steps},
                         **{hours_of(s): round(hours.get(s, 0), 2) for s in steps}}, kids)

    short = []

    selections = {}
    for code, acts in houses.items():
        planned, hours = {}, {}
        for a in acts:
            planned[a["step"]] = planned.get(a["step"], 0) + a["planned"]
            hours[a["step"]] = hours.get(a["step"], 0) + a["planned hours"]
        selections[code] = selected(code, planned, hours, SPECIFICATION, {
            "planned cost": round(sum(planned.values()), 2),
            "planned duration": round(sum(hours.values()), 2),
            "building": "apartment building" if code in APARTMENTS else "house"})
    print(f"steps a selected node brings that the house's schedule lacks: {short}")
    trace = []
    for code, acts in houses.items():
        for a in acts:
            if a["start"] is None:
                continue                                 # untracked: unreported, not zero
            trace += [record(code, a["step"], a["start"], "cost", round(a["cost"], 2)),
                      record(code, a["step"], a["start"], "duration", a["hours"])]
    build(DATASET_ID, process, spec(SPECIFICATION), selections, trace, lambda a: a, records=RECORDS)


if __name__ == "__main__":
    derive()
