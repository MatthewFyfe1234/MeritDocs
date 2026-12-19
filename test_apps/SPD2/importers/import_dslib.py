"""Imports the DSLIB IT dataset: reads its source workbooks and writes the model's JSON files.

The projects (PROJECTS) are one client's IT projects of 2015 in DSLIB that follow its phase template,
analysis, design, development and test, by activity type. From each project's schedule it takes the leaf
activities, their links, the employee each was assigned, and, from the last tracking period, each one's
actual start, duration and cost. An activity done for one subsystem ("design - dwh", "build hp") is taken
at its phase's step, the subsystem an instance of that step's component node, so a project's subsystems
scale the step. What the data does not record is supplied by the tables below, each a reasoned choice:
the jobs, the master specification and its mapping, the products' names and the order of steps within
each job. See data/dslib-it/REPORT.md for what the data cannot support.

Usage:
    py -m importers.import_dslib fetch  fetch DSLIB's release, its IT projects into data/dslib-it/source/, its
                                        construction projects into data/dslib-construction/source/
    py -m importers.import_dslib        (re)import data/dslib-it/ from it
    py -m importers.import_dslib without=C2015-26   the same without those projects, for a run without them
"""

import re
import sys
import urllib.request
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from business import DATA
from business.structure.derivation import reaches
from business.structure.process import read_master_process
from importers.common import build, instance, record, records_as, slug
from importers.xlsx import workbook

DATASET_ID = "dslib-it"
RECORDS = records_as("start", "duration", None)        # dated at the activity's actual start; working hours, no
                                                        # calendar between them
RELEASE = ("https://github.com/MarioVanhoucke/DSLIB-Dynamic-Scheduling-Empirical-Project-Library/releases/download/"
           "DSLIB_v3.4/DSLIB3.4.zip")
ANALYSIS = "DSLIB_Analysis_Sheet.xlsx"
SOURCE = DATA / DATASET_ID / "source" / "Excel"
HOURS_A_DAY = 8                                  # the schedules' working days, as the project cards state

# The client's IT projects (C2015-10 to C2015-26) on its phase template; C2015-12's functions, named in Dutch,
# are its subsystems, as the others' are. C2015-25 is another client's event. Until 2026-12-02 C2015-17 (its design
# and build named by system, "BPA", "CDM", "classic - auto") and C2015-26 (a build on SAP, 214 activities) were left
# out; their phases place their activities (PHASED), so they are in, C2015-26 also tested without (py -m
# importers.import_dslib without=C2015-26).
PROJECTS = ["C2015-10", "C2015-11", "C2015-12", "C2015-13", "C2015-14", "C2015-15", "C2015-16", "C2015-17",
            "C2015-18", "C2015-19", "C2015-20", "C2015-21", "C2015-22", "C2015-23", "C2015-24", "C2015-26"]

# The job of a step, matched in order against its name (or the name's activity-type prefix).
# Inferred: the dataset records no roles, only anonymous employees per project.
JOBS = [
    ("PM", "Project management", ["kick-off", "project management", "validation and support"]),
    ("BA", "Business analysis", ["requirements", "analysis"]),
    ("DS", "Design", ["design"]),
    ("DV", "Development", ["development", "coding", "bug fixing", "technical assembly"]),
    ("TS", "Testing", ["test", "uat"]),
    ("OP", "Operations", ["deploy"]),
]

# The activities of the projects whose names do not follow the template, placed by the phases above them in the
# schedule (2026-12-02): (project, phase path, name, step, subsystem), matched in order on the lower-cased path of the
# phases beneath the project and the activity's name; the subsystem the activity's own name, or the phase it is in
# ("weekly file", "account statement"), or none. Unmatched names are classified as the others' are (classify).
# C2015-17 designs and builds each system or product line ("BPA", "classic - auto") as a subsystem; C2015-26 builds
# each file or function on SAP (ABAP, Java, interfaces) as a subsystem, its technical design, code and unit tests
# per subsystem, its governance validations with project management, its service handover (manual, service level,
# CMDB, the as-built documents) with the deployment, where the handover lands (SERVICE; a step of its own until review
# the same day, which only C2015-26 ran, so it could not be forecast from the others, and every project's testing
# passed through it)
SERVICE = "deploy to production"
PHASED = [
    ("C2015-17", r"supporting tasks", r".*", "project management", None),
    ("C2015-17", r"analysis", r"analysis - (business analysis|i/o services)", "business analysis", None),
    ("C2015-17", r"analysis", r"analysis - (datamodel|solution concept)", "analysis - conceptual design", None),
    ("C2015-17", r"design", r"sad/interface design|web - user interface design", "user interface design", None),
    ("C2015-17", r"design", r"web - user interface integratie", "design - integration (mapping)", None),
    ("C2015-17", r"design", r".*", "technical design", "name"),
    ("C2015-17", r"build", r"gp - technical assembly test", "technical assembly test", None),
    ("C2015-17", r"build", r".*", "coding", "name"),
    ("C2015-17", r"test ict", r"bugfixing", "bug fixing", None),
    ("C2015-17", r"ondersteuning", r".*", "validation and support", None),
    ("C2015-26", r"define.*", r"kick-off meeting|project charter \(scope definition\)", "kick-off", None),
    ("C2015-26", r"define.*", r".*", "project management", None),
    ("C2015-26", r"design > blueprint set", r"functional analysis.*", "business analysis", None),
    ("C2015-26", r"design > blueprint set", r"architecture analysis", "analysis - conceptual design", None),
    ("C2015-26", r"design.*", r".*", "project management", None),
    ("C2015-26", r"build > preparation it test strategy", r".*", "test coordination", None),
    ("C2015-26", r"build > service preparation", r"service manual draft", SERVICE, None),
    ("C2015-26", r"build > (service preparation|build phase - validation)", r".*", "project management", None),
    ("C2015-26", r"build > .*", r"build/technical design|design|spec .*", "technical design", "phase"),
    ("C2015-26", r"build > .*", r"(business )?ut.*", "test execution", "phase"),
    ("C2015-26", r"build > .*", r"deployment", "deploy to production", None),
    ("C2015-26", r"build > .*", r".*", "coding", "phase"),
    ("C2015-26", r"implement > certificates", r".*", "deploy to production", None),
    ("C2015-26", r"implement > integration testing.*", r"defect.*", "bug fixing", None),
    ("C2015-26", r"implement > (integration testing.*|p2p testing)", r".*", "test execution", None),
    ("C2015-26", r"implement > business acceptance testing.*", r".*", "uat support", None),
    ("C2015-26", r"implement > service preparation", r"sla review|service budget agreement|production handbook"
                                                     r"|service manual", SERVICE, None),
    ("C2015-26", r"implement > deploy on production", r"pin testing.*", "deploy to production", None),
    ("C2015-26", r"implement.*", r".*", "project management", None),
    ("C2015-26", r"close > hand-over preparation", r".*", SERVICE, None),
    ("C2015-26", r"close > hand-over", r"service manual|cmdb check", SERVICE, None),
    ("C2015-26", r"close.*", r".*", "project management", None),
]

# What the client agrees to buy: (name, dataset activities and milestones it comes from, children).
# Its steps (the mapping) are the activities among them; a project selects a node where any of them, or
# any of its children's, appear in its schedule. A node necessitates the same steps in every project, and the
# projects take or leave nearly every step on its own (no two projects hold the same set), so the products of
# those steps sit on nodes of their own beneath what they belong to (2026-11-28): the solution's components, one
# instance for each subsystem worked on (and one for the work done for none), each with its technical design, code
# and tests where its own activities are recorded; the documents; and the information system as a whole, its
# assembly, fixes, test cases, test plan, regression and acceptance tests. Until 2026-11-28 a subsystem's design,
# code and tests were three nodes apart, each under a different parent, and an empty handover node stood for two
# milestones.
SPECIFICATION = ("Delivered solution", ["kick-off", "project management", "go live"], [
    ("Validated solution", ["validation and support"]),
    ("Production release", ["deploy to production"]),
    ("Requirements specification", ["requirements", "requirements validated"]),
    ("Functional analysis", ["analysis validated"], [
        ("Business analysis", ["business analysis"]),
        ("Conceptual design", ["analysis - conceptual design"]),
    ]),
    ("Design documents", ["design validated"], [
        ("User interface design", ["user interface design"]),
        ("Integration mapping", ["design - integration (mapping)"]),
        ("ISP design", ["design - isp design"]),
    ]),
    ("Component", ["development completed"], [
        ("Component design", ["technical design"]),
        ("Component code", ["coding"]),
        ("Component tests", ["test execution"]),
    ]),
    ("Information system", ["ict test completed"], [
        ("Assembled build", ["technical assembly test"]),
        ("Fixes", ["bug fixing"]),
        ("Regression tests", ["test ict - regression testing"]),
        ("Acceptance tests", ["uat support", "uat completed"]),
    ]),
    # testing's own deliverables, beside the system rather than parts of it (2026-11-30)
    ("Test documentation", [], [
        ("Test plan", ["test coordination"]),
        ("Test cases", ["test preparation"]),
    ]),
])

# The milestones, each named as a thing (what it stands for); a link through one carries its source step's own
# product (MADE), not the milestone's name
PRODUCTS = {
    "go live": "Live system",
    "requirements validated": "Validated requirements",
    "analysis validated": "Validated analysis",
    "design validated": "Validated design",
    "development completed": "Completed build",
    "code freeze": "Frozen code baseline",
    "ict test completed": "ICT-tested build",
    "uat completed": "Accepted release",
    "release handover": "Release package",
    "full handover to uat": "Handover package",
}

# The steps of each job, in the order they are worked and drawn, each passing its product to the next (WITHIN).
JOB_ORDER = [
    ["kick-off", "project management", "validation and support"],
    ["requirements", "business analysis", "analysis - conceptual design"],
    ["technical design", "design - integration (mapping)", "user interface design", "design - isp design"],
    ["coding", "technical assembly test", "bug fixing"],
    ["test coordination", "test preparation", "test execution", "test ict - regression testing", "uat support"],
    ["deploy to production"],
]

# Activity names that are synonyms across the projects, each mapped to one name, the workbooks being left
# as published. Judged from the names and phases alone: the data does not say two activities are the same.
SYNONYMS = {
    "analysis - business analysis": "business analysis",
    "design - technical design": "technical design",
    "design - user interface design": "user interface design",
    "development - bugfixing": "bug fixing",
    "bugfixing": "bug fixing",
    "development - bugfixing and support": "bug fixing",
    "development - build isp": "coding",
    "development - coding": "coding",
    "development - technical assembly": "technical assembly test",
    "development - technical assembly test": "technical assembly test",
    "full handover": "full handover to uat",
    "implementation - put in production": "deploy to production",
    "test ict - test coordination": "test coordination",
    "test ict - test execution": "test execution",
    "test ict - test preparation": "test preparation",
    "uat - test execution support": "uat support",
    "uat - test support": "uat support",
    # the siblings' names
    "analysis - solution concept": "analysis - conceptual design",
    "analysis - functioneel": "business analysis",
    "analysis - support by code & test": "business analysis",
    "analyse": "business analysis",
    "analyse aia": "business analysis",
    "design - cdm/process design": "technical design",
    "design - sad/interface design": "user interface design",
    "design front": "user interface design",
    "design mapping": "design - integration (mapping)",
    "development - tat testing": "technical assembly test",
    "build - technical assembly test": "technical assembly test",
    "build - bugfixing": "bug fixing",
    "test ict - build bugfixing": "bug fixing",
    "ipad: fixing blocking issues": "bug fixing",
    "test ict - distributiekanaal - prep": "test preparation",
    "test ict - test support": "test coordination",
    "test ict - test uitvoering": "test execution",
    "ict test": "test execution",
    "implementation - preparation": "deploy to production",
    "execution": "deploy to production",
    # C2015-12's: its analysis done function by function, each at the one business analysis step (the thirteen
    # others have no subsystems at analysis); its test preparation. Its "uat" is a milestone, no work recorded.
    "analysis - aanpassing aanbieding": "business analysis",
    "analysis - boeking teruggave": "business analysis",
    "analysis - convertie teruggaves": "business analysis",
    "analysis - lay-out brief": "business analysis",
    "analysis - methode fractioneren": "business analysis",
    "analysis - proces opzetten": "business analysis",
    "analysis - stopzetten afbetalingsplan": "business analysis",
    "test ict - preparation": "test preparation",
    # their milestones
    "development dwh completed": "development completed",
    "development mf completed": "development completed",
    "build completed": "development completed",
    "uitbreiding rapportering completed": "development completed",
    "pod ipad completed": "development completed",
    "test dwh completed": "ict test completed",
    "testing mf completed": "ict test completed",
    "test ict completed": "ict test completed",
    "design completed": "design validated",
    "full handover ict > uat": "full handover to uat",
    "go live mf": "go live",
}

# An activity done for one subsystem: its name's pattern, the step it is taken at, and the subsystem, named
# as the client names it, "corp/aia" as "aia". Matched after SYNONYMS, on names not already a step's.
COMPONENTS = [
    (r"(?:design|deisgn)(?: -)? data design.*", "technical design", "data"),
    (r"(?:design|deisgn)(?: -)? (.+)", "technical design", None),
    (r"(?:development - coding|development -|build -|build|uitbreiding(?: service)?) (.+)", "coding", None),
    (r"(?:testing|test ict - |test|ipad: test) ?(.+?)(?: - exec)?", "test execution", None),
]
ALIASES = {"corp/aia": "aia", "stored procedures a": "stored procedures", "stored procedures b": "stored procedures"}
# The node a subsystem's activity at each step instances, beneath the subsystem's component
COMPONENT = "Component"
COMPONENT_NODES = {"technical design": "Component design", "coding": "Component code",
                   "test execution": "Component tests"}

# What each step makes, the product its arcs carry where no milestone names it (each step's "<step> output" until
# 2026-11-28)
MADE = {"kick-off": "Scope and plan", "project management": "Project direction",
        "validation and support": "Validation reports",
        "requirements": "Requirements", "business analysis": "Business analysis",
        "analysis - conceptual design": "Conceptual design", "technical design": "Technical design",
        "design - integration (mapping)": "Integration mapping", "user interface design": "User interface design",
        "design - isp design": "ISP design", "coding": "Code", "technical assembly test": "Assembled build",
        "bug fixing": "Fixes", "test preparation": "Test cases", "test coordination": "Test plan",
        "test execution": "Test results", "test ict - regression testing": "Regression results",
        "uat support": "Acceptance test results", "deploy to production": "Production release"}

# The order of the phases, by job: each phase's work passes to the next. Reasoned: the schedules link
# activities only in part, timing the rest by fixed dates. Project management, a short kick-off, comes
# before them all (see derive_process).
PHASE_ORDER = ["BA", "DS", "DV", "TS", "OP"]

# Project management hands the work the agreed scope and plan at kick-off, then runs alongside it to the handover
# (2026-11-30). The schedules record it as one level-of-effort activity over the whole project (7% to 26% of each
# project's hours), so an arc from it would put its whole span ahead of the work. What it hands over is taken apart
# as a kick-off step: no schedule records one, so it is dated at the project's first recorded work, with no duration
# or cost (project management's recording begins weeks or months after the work in C2015-16, -20 and -24). The kick-off takes the request and passes the scope and plan to project management's ongoing work and to the
# analysts (KICK_OFF); the schedules' links from project management (to conceptual and technical design), which tie
# those steps' dates to the kick-off, are taken as the kick-off's (LEVEL). Project management's product leaves the
# process at closure: an arc into the release would put its whole span ahead of it.
# Validation and support is the same kind of work: in the schedules' "supporting tasks" phase beside project
# management, linked from it, recurring through the project (up to seven times in C2015-12, beginning before design
# there and in C2015-19), not the business's validation of the delivered solution. So it is level-of-effort too, fed
# by the kick-off, its product leaving at closure (2026-11-30; before, fed by coding and, briefly, feeding bug fixing).
LEVEL = {"project management", "validation and support"}
KICK_OFF = "kick-off"
KICKS_OFF = [(KICK_OFF, "requirements"), (KICK_OFF, "business analysis"), (KICK_OFF, "validation and support")]

# Within a job, each step passes its product to the next, in JOB_ORDER, a project's skipped step passing it on
# down the line: one agent works a job's steps in turn. Not from a level-of-effort step.
# Not in the design job (2026-11-30): its documents are each worked from the analysis (ENTRY), not from one another,
# and the records' order among them varies (UI design before integration mapping, integration before technical design)
WITHIN = [(u, v) for job in JOB_ORDER if job is not JOB_ORDER[2] for u, v in zip(job, job[1:]) if u not in LEVEL]

# The steps of a job that the previous phase's steps feed: the first, but every design deliverable, each worked from
# the analysis.
ENTRY = {"DS": JOB_ORDER[2]}

# Into testing, whose steps take different inputs, in place of each development step feeding the first testing
# step: the test plan is drawn up from the design, then the cases written to it (test coordination before test
# preparation, as in three projects' dates), and test execution runs them on the build. Test execution passes the
# defects it finds to bug fixing, whose fixes go to the regression tests, the retest (2026-11-30; before, the assembly
# test fed bug fixing and bug fixing fed test execution, fixes ahead of the testing that finds the defects, against
# three projects' dates). Reasoned from how the work depends, not from the records' order (typed in after the fact).
TESTING = ([(u, v) for u in JOB_ORDER[2] for v in ("test coordination", "test preparation")]
           + [("coding", "test execution"), ("technical assembly test", "test execution"),
              ("test execution", "bug fixing"), ("bug fixing", "test ict - regression testing")])
# What the tests pass to bug fixing: the defects found. The assembly test is a test too, and in C2015-11 and C2015-19,
# with no testing step, the only source of bug fixing's work (a product passes only through skipped steps of its
# receiving step's job)
FOUND = {("test execution", "bug fixing"): "Defects found", ("technical assembly test", "bug fixing"): "Defects found"}
# The schedules' links that pass no product, left out: a link stays where the later step works on, or needs, the
# earlier one's product. C2015-13 schedules bug fixing after test preparation, a date link: bug fixing works on the
# defects testing finds, not the test cases (2026-11-30)
NOT_PASSED = {("test preparation", "bug fixing")}

# Every step in one order the reasoned arcs agree with: the kick-off and the supporting work, the phases, bug fixing
# after test execution and before the regression tests. A schedule's link backwards in it, which the reasoned arcs
# would close into a cycle, is left out.
SEQUENCE = (JOB_ORDER[0] + [n for job in JOB_ORDER[1:3] for n in job] + ["coding", "technical assembly test"]
            + JOB_ORDER[4][:3] + ["bug fixing"] + JOB_ORDER[4][3:] + JOB_ORDER[5])

# What leaves the process: the production release, the project's delivery, and the supporting work's products at
# closure (2026-11-30; before, every step ending some project's work, though the derivation passes a skipped step's
# inputs on to its output)
LEAVES = ["deploy to production"]

# Not delivery steps: post go-live support is aftercare, to be recorded as metrics against the steps it
# follows, not modelled as a step
EXCLUDED = {"post implementation - post go live support"}

ACRONYMS = {"isp", "ict", "uat"}
INTO = "Request"                                 # what comes into the process from outside


def norm(name):
    """An activity's name, lower-cased and spaced as one, its synonyms taken as one (see SYNONYMS)."""
    name = " ".join(str(name).lower().split())
    return SYNONYMS.get(name, "ict test" if name == "test ict" else name)


def classify(name):
    """An activity's step or milestone name (see norm), and the subsystem it was done for, if any (see
       COMPONENTS)."""
    name = norm(name)
    if name not in {n for job in JOB_ORDER for n in job} and name not in PRODUCTS:
        for pattern, step, component in COMPONENTS:
            if m := re.fullmatch(pattern, name):
                found = component or m.group(1).strip()
                return step, ALIASES.get(found, found)
    return name, None


def pretty(name):
    name = " ".join(w.upper() if w in ACRONYMS else w for w in name.split(" "))
    return name[:1].upper() + name[1:]


def label(name):
    """A step's short name: its activity type dropped, "Design - ISP design" as "ISP design"."""
    return pretty(name.split(" - ", 1)[-1])


def job_of(name):
    key = name.split(" - ")[0]
    for j, _, words in JOBS:
        if any(w in key for w in words):
            return j
    raise ValueError(f"no job for {name!r}")


def hours(text):
    """A ProTrack duration, "6d 4h" or "30m", in working hours."""
    total = 0.0
    for amount, unit in re.findall(r"([\d.]+)\s*([dhm])", str(text or "")):
        total += float(amount) * {"d": HOURS_A_DAY, "h": 1, "m": 1 / 60}[unit]
    return total


def moment(serial):
    """An Excel date, a serial day count, as an ISO date and time."""
    return (datetime(1899, 12, 30) + timedelta(days=float(serial))).isoformat(timespec="minutes")


def placements(schedule, project):
    """The step and subsystem of each row of a project's baseline schedule, {row id: (step, subsystem)}: by its phases
       for a project in PHASED (a milestone aside), else by its name (classify)."""
    wbs = {str(r[2]): norm(r[1]) for r in schedule}

    def placed(r):
        if hours(r[7]) != 0:
            code = str(r[2]).split(".")
            path = " > ".join(wbs.get(".".join(code[:k]), "") for k in range(2, len(code)))
            for p, phase, name, step, sub in PHASED:
                if p == project and re.fullmatch(phase, path) and re.fullmatch(name, norm(r[1])):
                    return step, {"name": norm(r[1]), "phase": path.split(" > ")[-1], None: None}[sub]
        return classify(r[1])

    return {r[0]: placed(r) for r in schedule}


def activities(schedule):
    """The rows of a baseline schedule that are activities, the project and its phases left out."""
    codes = [str(r[2]) for r in schedule]
    return [r for r in schedule if str(r[2]).count(".") >= 2
            and not any(c.startswith(str(r[2]) + ".") for c in codes)]


def steps_of(schedule, project, recorded):
    """{activity id, as text: the step its record is kept under}, for the activities at the steps recorded."""
    named = placements(schedule, project)
    step = {str(r[0]): slug(named[r[0]][0]) for r in activities(schedule)}
    return {a: s for a, s in step.items() if s in recorded}


def read_project(path):
    """One project's leaf activities, milestones included: {id, name, milestone, preds, employee, start,
       hours, cost, planned hours, planned cost}, start, hours and cost from the last tracking period, the
       actuals, the planned from the baseline schedule."""
    sheets, rows = workbook(path)
    schedule = [r for r in rows("Baseline Schedule")[2:] if r and r[0] is not None]
    by_id = {r[0]: r for r in schedule}
    tracking = [s for s in sheets if s.startswith("Project Control") or re.fullmatch(r"TP\d+", s)]
    actual = {r[0]: r for r in rows(tracking[-1])[3:] if r and r[0] is not None}
    cell = lambda r, k: r[k] if len(r) > k else None
    named = placements(schedule, path.stem.split(" ")[0])
    acts = []
    for r in activities(schedule):
        a = actual.get(r[0], [])
        name, component = named[r[0]]
        acts.append({
            "id": r[0],
            "name": name,
            "component": component,
            "milestone": hours(r[7]) == 0,
            "preds": [named[m.group()][0] for m in re.finditer(r"\d+", str(r[3] or "")) if m.group() in by_id],
            "employee": (str(cell(r, 8) or "").split(";")[0].strip() or None),
            "start": moment(cell(a, 11)) if cell(a, 11) else None,
            "hours": hours(cell(a, 12)),
            "cost": float(cell(a, 18) or 0),
            "planned hours": hours(r[7]),                # the baseline schedule's, known before the work
            "planned cost": float(r[13] or 0),
        })
    return acts


def fetch():
    """DSLIB's release, downloaded and sorted by the sector its analysis sheet gives each project: IT into this
       dataset's source, construction into the construction dataset's, the rest (engineering, events, mobility,
       education) left out; the analysis sheet and readme into both."""
    import io
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        archive = f"{tmp}/release.zip"
        urllib.request.urlretrieve(RELEASE, archive)
        with zipfile.ZipFile(archive) as z:
            files = {n.split("/", 1)[1]: n for n in z.namelist()
                     if n.startswith("DSLIB 3.4/") and not n.endswith("/") and "/." not in n}
            names, rows = workbook(io.BytesIO(z.read(files[ANALYSIS])))
            sector = {r[0].strip(): r[3] for r in rows("DSLIB") if r and r[0] and re.match(r"C\d{4}-\d", r[0])}
            for inner, name in files.items():
                if inner in (ANALYSIS, "Readme.rtf"):
                    to = [DATASET_ID, "dslib-construction"]
                else:
                    m = re.match(r"(C\d{4})-(\d+)", inner.split("/")[-1])
                    s = (sector.get(f"{m[1]}-{int(m[2]):02d}") or "") if m else ""
                    to = ["dslib-construction"] if s.lower().startswith("construction") else [DATASET_ID] if s == "IT" \
                        else []
                for dataset in to:
                    path = DATA / dataset / "source" / inner
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(z.read(name))


def derive(without=()):
    """without: projects left out, for a run without them (the SAP build's sensitivity, 2026-12-02)."""
    projects = {path.stem.split(" ")[0]: read_project(path) for path in sorted(SOURCE.glob("*.xlsx"))
                if path.stem.split(" ")[0] in PROJECTS and path.stem.split(" ")[0] not in without}
    for acts in projects.values():                       # the kick-off, at the project's first recorded work (KICK_OFF),
        pm = next((a for a in acts if a["name"] == "project management"), None)   # where the schedule has none
        if pm and not any(a["name"] == KICK_OFF for a in acts):
            first = min(a["start"] for a in acts if a["start"] and not a["milestone"])
            acts.append({**pm, "id": f"{pm['id']}-kick-off", "name": KICK_OFF, "component": None, "milestone": False,
                         "preds": [], "start": first, "hours": 0.0, "cost": 0.0, "planned hours": 0.0,
                         "planned cost": 0.0})
    every ={a["name"]: a["milestone"] for acts in projects.values() for a in acts if a["name"] not in EXCLUDED}
    steps = sorted(n for n, milestone in every.items() if not milestone)
    ordered = [n for job in JOB_ORDER for n in job]
    if sorted(ordered) != steps or any(len({job_of(n) for n in job}) != 1 for job in JOB_ORDER):
        raise ValueError("JOB_ORDER must list every step once, one job each")

    names = {agent(p, a["employee"]): f"{a['employee']} ({p})" for p, acts in projects.items() for a in acts
             if a["employee"]}
    build(DATASET_ID, derive_process(projects, steps), derive_specification(every, steps),
          derive_selections(projects, steps), derive_trace(projects), lambda a: names[a], records=RECORDS)


END = "go live"                                  # the milestone that closes a project: what reaches it leaves


def links(projects, steps):
    """Each pair of steps the schedules link, directly or through milestones, (u, v): the milestone the
       product passes through, if any, the first where there are several. A step whose work reaches END
       through milestones is linked to outside the process, (u, None), through the milestone most projects
       pass it through, the earliest project's where they tie, so one project's way to go live does not
       rename what the others pass on."""
    found, exits = {}, defaultdict(Counter)
    for acts in projects.values():
        succ = defaultdict(set)
        for a in acts:
            for u in a["preds"]:
                succ[u].add(a["name"])
        for u in steps:
            frontier = [(v, None) for v in succ[u]]
            seen, out = set(), None
            while frontier:
                v, via = frontier.pop()
                if v in EXCLUDED or v in seen:
                    continue
                seen.add(v)
                if v in steps:
                    found.setdefault((u, v), via)
                else:                                    # a milestone: the product passes on through it
                    if v == END and out is None:
                        out = via or v
                    frontier += [(w, via or v) for w in succ[v]]
            if out is not None:
                exits[u][out] += 1
    for u, through in exits.items():
        found[(u, None)] = through.most_common(1)[0][0]
    return found


def derive_process(projects, steps):
    """G: the steps in their jobs, and the arcs carrying products, each marked with its basis: "data"
       where a schedule links the steps, "reasoned" where this importer adds the link.

       Within a job, each step passes its product to the next (WITHIN, reasoned). Between jobs, a link the schedules
       record carries its source step's product (MADE), through a milestone or direct (data; until 2026-11-30 named
       after the milestone, which merged several steps' products under one name). Between phases, each step of one passes its work to the next's
       entry steps in PHASE_ORDER, its first or as ENTRY gives, and into testing by step (TESTING)
       (reasoned), so the link holds whichever steps a project runs, a path passing through skipped steps
       of the receiving job. The request comes in from outside to every step nothing feeds, project management
       among them, level-of-effort, ahead of no step and handing its output out at the end (LEVEL); a step that
       ends some project's work, its product reaching none
       of the project's other steps, hands the solution over, out of the process (reasoned). A step's work
       reaching go live through milestones alone is not taken as leaving: the milestones are a checklist, and
       its product goes on to later steps."""
    arcs = []
    for u, v in WITHIN:
        arcs.append({"product": FOUND.get((u, v), MADE[u]), "src": slug(u), "tgt": slug(v), "basis": "reasoned"})
    backwards = []
    for (u, v), via in sorted(links(projects, steps).items(), key=lambda kv: (kv[0][0], kv[0][1] or "")):
        if v is not None and job_of(u) != job_of(v) and SEQUENCE.index(u) > SEQUENCE.index(v):
            backwards.append((u, v))
        elif v is None:
            continue                     # reaching go live through milestones, a checklist: the product goes on
        elif u in LEVEL:                 # ties the step's dates to the kick-off: the kick-off's link (LEVEL)
            if job_of(v) != job_of(u) and (slug(KICK_OFF), slug(v)) not in {(a["src"], a["tgt"]) for a in arcs}:
                arcs.append({"product": MADE[KICK_OFF], "src": slug(KICK_OFF), "tgt": slug(v), "basis": "data"})
        elif (u, v) in NOT_PASSED:
            continue                     # a date link, no product passed (NOT_PASSED)
        elif job_of(u) != job_of(v):                    # what its source step makes, not the milestone it passes
            arcs.append({"product": FOUND.get((u, v), MADE[u]), "src": slug(u), "tgt": slug(v),   # (2026-11-30;
                         "basis": "data"})       # FOUND's name on a schedule's link too, 2026-12-02)
    print(f"schedule links left out, backwards in SEQUENCE: {backwards}")
    linked = {(a["src"], a["tgt"]) for a in arcs}
    first = {job_of(job[0]): job[0] for job in JOB_ORDER}   # each job's first step
    for before, after in zip(PHASE_ORDER, PHASE_ORDER[1:]):
        if (before, after) == ("DV", "TS"):
            continue                                     # into testing by step (TESTING)
        for u in next(job for job in JOB_ORDER if job_of(job[0]) == before):
            for v in ENTRY.get(after, [first[after]]):
                if (slug(u), slug(v)) not in linked:
                    arcs.append({"product": MADE[u], "src": slug(u), "tgt": slug(v), "basis": "reasoned"})
    for u, v in TESTING:
        if (slug(u), slug(v)) not in linked:
            arcs.append({"product": FOUND.get((u, v), MADE[u]), "src": slug(u), "tgt": slug(v), "basis": "reasoned"})
    for u, v in KICKS_OFF:
        if (slug(u), slug(v)) not in {(a["src"], a["tgt"]) for a in arcs}:
            arcs.append({"product": MADE[u], "src": slug(u), "tgt": slug(v), "basis": "reasoned"})
    fed = {a["tgt"] for a in arcs}
    for n in steps:                                      # the request comes in to every step nothing feeds: the
        if slug(n) not in fed:                           # kick-off (2026-11-30; before, requirements and technical
            arcs.append({"product": INTO, "src": None, "tgt": slug(n), "basis": "reasoned"})   # design apart)
    process = {
        "jobs": [{"id": j, "name": name} for j, name, _ in JOBS],
        "steps": [{"id": slug(n), "name": label(n), "job": job_of(n)} for n in [s for job in JOB_ORDER for s in job]],
        "arcs": arcs,
        "metrics": [{"name": "duration", "kind": "numerical"}, {"name": "cost", "kind": "numerical"}],
    }
    # what leaves: the release and the supporting work's products (LEAVES, LEVEL), and the product of a step that
    # ends some project's work, reaching none of its other steps: 11 projects run no release, and a product passes
    # only through skipped steps of its receiving step's job, so cannot reach the outside through the release
    G = read_master_process(process)
    ends = set()
    for acts in projects.values():
        taken = {slug(a["name"]) for a in acts if a["name"] in steps}
        ends |= {s for s in taken if not any(e.src == s and reaches(e, v, taken, G) for e in G.arcs for v in taken)}
    for n in [s for s in LEAVES + sorted(LEVEL) if s in steps] + [s for s in steps if slug(s) in ends]:
        if (slug(n), None) not in {(a["src"], a["tgt"]) for a in arcs}:
            arcs.append({"product": MADE[n], "src": slug(n), "tgt": None, "basis": "reasoned"})
    return process


# What is known before the work starts, from the baseline schedule: each step's planned hours and cost, on the node
# that brings the step (a subsystem's node its subsystem's plan), the project's totals on the root
PLANNED = [{"name": "planned cost", "kind": "numerical"}, {"name": "planned duration", "kind": "numerical"}]


def derive_specification(every, steps):
    """T and its mapping: each node with the steps among the activities it comes from, each step brought by one
       node; a node bringing a step, and the root, described by the planned work (PLANNED)."""
    def build(name, sources, children=()):
        missing = [s for s in sources if s not in every]
        if missing:
            raise ValueError(f"{name}: not in the dataset: {missing}")
        brings = [slug(s) for s in sources if not every[s]]
        return {"id": slug(name), "name": name, "steps": brings, "descriptors": PLANNED if brings else [],
                "children": [build(*c) for c in children]}
    root = build(*SPECIFICATION)
    root["descriptors"] = PLANNED
    return root


def planned(acts, steps, component=False):
    """{step: {"planned cost", "planned duration"}}: the baseline schedule's, summed over the step's activities; with
       component given (a subsystem, or None for those done for none), only those done for it."""
    out = {}
    for a in acts:
        if a["name"] in steps and a["name"] not in EXCLUDED and (component is False or a["component"] == component):
            p = out.setdefault(a["name"], {"planned cost": 0.0, "planned duration": 0.0})
            p["planned cost"] += a["planned cost"]
            p["planned duration"] += a["planned hours"]
    return {s: {k: round(v, 2) for k, v in p.items()} for s, p in out.items()}


def agent(project, employee):
    """An employee's agent id, scoped to the project, the data lettering employees within a project only:
       Employee D in C2015-22 is 22-D."""
    return f"{project[-2:]}-{employee.split()[-1]}"


def derive_selections(projects, steps):
    """Each project's selection: the nodes whose activities or milestones its schedule contains, with
       their ancestors, the root always, bound to the project's planned totals; each node bringing a step bound to
       that step's planned work (see planned), a subsystem's to its subsystem's."""
    def plan(values):
        """The planned work of the steps a node brings, summed."""
        return {k: round(sum(p[k] for p in values), 2) for k in ("planned cost", "planned duration")} if values else {}

    def selected(project, acts, node):
        """The node's instances: for a component node one per subsystem done at its step, and one for its step's
           work done for none; else one where any of its activities or milestones, or its children's, appear."""
        name, sources, children = (node + ((),))[:3]
        brings = [s for s in sources if s in steps]
        if name == COMPONENT:                            # one per subsystem, and one for the work done for none
            at = {s for s in COMPONENT_NODES}
            groups = sorted({a["component"] for a in acts if a["name"] in at}, key=lambda c: (c is None, c or ""))
            out = []
            for c in groups:
                key = f"{slug(name)}-{slug(c)}" if c else None
                parts = [instance(project, slug(COMPONENT_NODES[s]), plan(list(planned(acts, [s], c).values())),
                                  key=f"{key or slug(name)}-{slug(COMPONENT_NODES[s])}")
                         for s in COMPONENT_NODES if any(a["name"] == s and a["component"] == c for a in acts)]
                out.append(instance(project, slug(name), {}, children=parts, key=key))
            return out
        kids = [k for c in children for k in selected(project, acts, c)]
        if not kids and not set(sources) & {a["name"] for a in acts if not a["component"]}:
            return []
        return [instance(project, slug(name), plan(list(planned(acts, brings).values())) if brings else {},
                         children=kids)]

    out = {}
    for project, acts in projects.items():
        root = (selected(project, acts, SPECIFICATION) or [instance(project, slug(SPECIFICATION[0]))])[0]
        work = planned(acts, steps)
        root["values"] = {**root["values"], **{k: round(sum(p[k] for p in work.values()), 2)
                                               for k in ("planned cost", "planned duration")}}
        out[project] = root
    return out


def derive_trace(projects):
    """One record per activity and metric: its actual duration in working hours and its actual cost, at
       its step, with its actual start and the employee assigned, no tools or materials. An activity
       repeated in a project gives several records at one step. An activity with no actuals in the last
       tracking period (two, in C2015-19) has no record: unreported, not zero."""
    trace = []
    for project, acts in projects.items():
        for a in acts:
            if not (a["milestone"] or a["name"] in EXCLUDED or a["start"] is None):
                who = [agent(project, a["employee"])] if a["employee"] else None
                trace += [record(project, slug(a["name"]), a["start"], m, round(a[k], 2), who, [], [])
                          for m, k in (("duration", "hours"), ("cost", "cost"))]
    return trace


if __name__ == "__main__":
    if sys.argv[1:] == ["fetch"]:
        fetch()
    else:
        derive([p for a in sys.argv[1:] if a.startswith("without=") for p in a.split("=", 1)[1].split(",")])
