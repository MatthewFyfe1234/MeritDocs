"""Imports the courts dataset: reads the SCALES sample's tables, as pulled, and writes the model's JSON files.

Each closed case is a project on one shared master process, its steps the stages of the Federal Rules of
Civil Procedure that any civil case can pass through (STEPS), each read from a dated, labelled docket entry
(READ) and its arcs the order the rules set (ARCS), reasoned, not in the data. A case selects the stages its
docket reached. Each step's duration is the days since its inputs arrived: since the latest of the steps
before it that the case reached. Who executed it is the case's assigned judge, its lawyers, or the judge a
settlement conference was held before (AGENTS), each disambiguated across cases by SCALES.

Usage:
    py -m importers.import_scales        (re)import data/scales/ from the case folders in data/scales/
"""

import csv
import re
from collections import Counter, defaultdict
from datetime import date

from business import DATA
from importers.common import build, instance, job_chain, record, records_as, same_job, specification

DATASET_ID = "scales"
RECORDS = records_as("end", "duration", 24)            # dated at the step's docket entry, its end, in days
SOURCE = DATA / "scales"                         # one folder of tables per case type pulled

JOBS = [("PA", "Plaintiff's attorney"), ("DA", "Defence attorney"), ("DJ", "District judge"),
        ("MJ", "Magistrate judge")]

# The steps, each in its job, in the rules' order
STEPS = [
    ("complaint", "Complaint", "PA"),                                   # Rule 3
    ("serve", "Serve the defendant", "PA"),                             # Rule 4
    ("mtd", "Motion to dismiss", "DA"),                                 # Rule 12(b)
    ("mtd-response", "Response to the motion to dismiss", "PA"),
    ("mtd-ruling", "Ruling on the motion to dismiss", "DJ"),
    ("answer", "Answer", "DA"),                                         # Rule 12(a)
    ("settlement", "Settlement conference", "MJ"),                      # Rule 16
    ("sj", "Motion for summary judgment", "DA"),                        # Rule 56
    ("sj-response", "Response to summary judgment", "PA"),
    ("sj-reply", "Reply on summary judgment", "DA"),                    # N.D. Ill. LR 56.1
    ("sj-ruling", "Ruling on summary judgment", "DJ"),
    ("close", "Close", "DJ"),
]
ORDER = [s for s, *_ in STEPS]

# What each step is read from
READ = {
    "complaint": "the first entry labelled complaint",
    "serve": "the earliest date a returned summons or waiver gives, the day served or the waiver's request sent",
    "mtd": "the first entry labelled a motion to dismiss, not filed by a plaintiff",
    "mtd-response": "the first response referring to it, not a reply",
    "mtd-ruling": "the first order or minute entry naming its docket number, then granted or denied",
    "answer": "the first entry labelled answer",
    "settlement": "the first minute entry recording a settlement conference held",
    "sj": "the first entry labelled a motion for summary judgment, not filed by a plaintiff",
    "sj-response": "the first response referring to it, not a reply",
    "sj-reply": "the first reply referring to it, by its filer",
    "sj-ruling": "the first order or minute entry naming its docket number, then granted or denied",
    "close": "the case's end date",
}

# Who executed each step
AGENTS = {
    "PA": "the plaintiffs' first listed lawyer; for the complaint of a plaintiff filing pro se, a shared stand-in",
    "DA": "the defendants' first listed lawyer",
    "DJ": "the assigned judge",
    "MJ": "the judge the settlement conference was held before, named in the entry",
}
PRO_SE = "pro-se"

# The order the rules set, each arc carrying a product; a case passes through the steps it skips
ARCS = [
    (None, "complaint", "Claim"),
    ("complaint", "serve", "Filed complaint"),           # past it where the docket dates no service (RATIONALE.md)
    ("serve", "mtd", "Served complaint"),
    ("mtd", "mtd-response", "Motion to dismiss"),
    ("mtd-response", "mtd-ruling", "Briefed motion to dismiss"),
    ("mtd-ruling", "answer", "Surviving claims"),
    ("answer", "settlement", "Joined issues"),
    ("answer", "sj", "Joined issues"),
    ("sj", "sj-response", "Motion for summary judgment"),
    ("sj-response", "sj-reply", "Opposed motion for summary judgment"),
    ("sj-response", "sj-ruling", "Opposed motion for summary judgment"),   # the reply is the movant's to make
    ("sj-reply", "sj-ruling", "Briefed motion for summary judgment"),
    ("sj-ruling", "close", "Summary judgment ruling"),
    ("settlement", "close", "Settlement terms"),
    ("close", None, "Court resolution"),
]
# The rule each arc follows, where one sets it (source/SOURCES.md); the answer's arcs are those 12(a) times
CITED = {
    (None, "complaint"): "FRCP 3",
    ("complaint", "serve"): "FRCP 4(c)",
    ("serve", "mtd"): "FRCP 12(b)",
    ("serve", "answer"): "FRCP 12(a)(1)(A)",
    ("mtd-ruling", "answer"): "FRCP 12(a)(4)",
    ("answer", "sj"): "FRCP 56(b)",
    ("sj", "sj-response"): "N.D. Ill. LR 56.1",
    ("sj-response", "sj-reply"): "N.D. Ill. LR 56.1",
}
BEFORE = {v: [u for u, w, _ in ARCS if w == v and u] for v in ORDER}
# Each step's product, carried on every arc from it: those of the rules' order and each move a case makes
# past steps it skips, a product leaving a job only from the step that makes it
PRODUCT = {u: p for u, _, p in ARCS if u}

# What a case takes on, after the courts model (viewer/models/courts) cut down to the nodes that necessitate
# the steps: (id, name, steps, descriptors, children)
CASE = ["case type", "origin", "jury demand", "pro se plaintiff", "plaintiffs", "defendants", "class action",
        "demanded", "sub-category"]
SPECIFICATION = ("resolution", "Court resolution", ["complaint", "close"],
                 [{"name": "case type", "kind": "categorical"},
                  {"name": "origin", "kind": "categorical"}, {"name": "jury demand", "kind": "categorical"},
                  {"name": "pro se plaintiff", "kind": "categorical"},
                  {"name": "plaintiffs", "kind": "numerical"}, {"name": "defendants", "kind": "numerical"},
                  {"name": "class action", "kind": "categorical"}, {"name": "demanded", "kind": "numerical"},
                  {"name": "sub-category", "kind": "categorical"}], [
    ("plaintiff", "Plaintiff's case", [], [], [
        # one a case, whatever its defendants: the first service, which the first answer waits on; its manner sets the
        # time to respond, 21 days or 60 (FRCP 12(a)(1)(A)), so it informs the response, not the serving
        ("notice", "Notice to the defendant", ["serve"],
         [{"name": "manner", "kind": "categorical", "steps": ["answer", "mtd"]}], []),
        ("dismissal-opposition", "Opposition to dismissal", ["mtd-response"], [], []),
        ("judgment-opposition", "Opposition to summary judgment", ["sj-response"], [], []),
    ]),
    ("defence", "Defence case", [], [], [
        ("answered", "Answer to the complaint", ["answer"], [], []),
        ("dismissal-motion", "Motion to dismiss", ["mtd"], [], []),
        ("judgment-motion", "Motion for summary judgment", ["sj"], [], []),
        ("judgment-reply", "Reply on summary judgment", ["sj-reply"], [], []),
    ]),
    ("rulings", "Rulings", [], [], [
        ("dismissal-ruling", "Ruling on dismissal", ["mtd-ruling"], [], []),
        ("judgment-ruling", "Ruling on summary judgment", ["sj-ruling"], [], []),
    ]),
    ("settlement-concern", "Settlement", [], [], [
        ("conference", "Settlement conference", ["settlement"], [], []),
    ]),
])
NODE = {s: n for n, _, steps, _, _ in [c for g in SPECIFICATION[4] for c in g[4]] for s in steps}
GROUP = {c[0]: g[0] for g in SPECIFICATION[4] for c in g[4]}

JURY = {"P": "Plaintiff", "D": "Defendant", "B": "Both", "N": "None"}
# The case types pulled, by the nature-of-suit code their folder is named after
CASE_TYPES = {"190": "Contract", "440": "Other civil rights", "442": "Employment", "480": "Consumer credit",
              "710": "Fair labor standards", "791": "ERISA"}
METRICS = [{"name": "duration", "kind": "numerical"},              # days
           {"name": "ruling", "kind": "categorical", "steps": ["mtd-ruling", "sj-ruling"]}]   # granted or denied

RETURNED = re.compile(r"\banswer\s+due\b|(?<!un)\bexecuted\b", re.I)       # a summons or waiver returned, service made
DATED = re.compile(r"\bon\s+(\d{1,2})/(\d{1,2})/(\d{4})", re.I)         # the day served, or the waiver sent
BY_PLAINTIFF = re.compile(r"\bby\s+(?:the\s+)?plaintiff", re.I)
REPLY = re.compile(r"^\s*(?:REPLY|RESPONSE\s+by\s+(?:the\s+)?Defendant)", re.I)        # by its filer, at the start
# Words before a motion's number that make the decision another motion's, one about it: for more time to answer it, to
# withdraw, join or stay it, for leave on it (2026-12-15: before, read as deciding it)
ABOUT = re.compile(r"(?:\b(?:motion|request)s?\b(?:\s+\d+)?,?\s+(?:for|to)\s+(?:\S+\s+){0,6}?(?:extension|extend|leave|"
                   r"withdraw|join|stay|submit|limited discovery)\b|\bextension\s+(?:of time|motion)\b)"
                   r"(?:(?!\b(?:granted|denied)\b)[^.;])*?\b(?:motions?|regarding)\b(?:(?!\b(?:granted|denied)\b)[^.;])*$",
                   re.I)
BOTH = re.compile(r"\band\b[^.;]*\bmotion", re.I)       # two motions decided together, where they "are" granted
A_COUNT = re.compile(r"\d+\s+(?:pages?|days?)\b", re.I)          # a number that is no docket number
HELD = re.compile(r"settlement conference[^.]{0,60}?\bheld\b", re.I)
BEFORE_JUDGE = re.compile(r"before (?:the )?Honorable (?:Magistrate Judge )?([A-Z][A-Za-z.'\- ]+?)\s*:")


def rows(folder, name):
    with open(folder / f"{name}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def short(uri):
    return uri.rsplit("/", 1)[-1]


class Sources:
    """The tables of every case-type folder pulled, by case."""
    def __init__(self):
        self.cases, self.props, self.entries = {}, defaultdict(dict), defaultdict(list)
        self.judge, self.judges = {}, {}                  # assigned judge by case; name by judge entity
        self.lawyers = defaultdict(lambda: {"initiating": [], "defendant": []})
        self.party_counts = defaultdict(Counter)        # each case's parties by side
        self.names = {}
        labels, refs, side, case_of = defaultdict(set), defaultdict(list), {}, {}
        self.case_type = {}
        for folder in sorted(SOURCE.glob("ilnd-*")):
            kind = CASE_TYPES[folder.name.split("-")[1]]
            for r in rows(folder, "cases"):
                if r["end_date"]:
                    self.cases[r["case"]] = r
                    self.case_type[r["case"]] = kind
            for r in rows(folder, "case_properties"):
                self.props[r["case"]][r["property"]] = r["value"]
            for r in rows(folder, "judges"):
                name = r["name"].replace("Honorable ", "").strip()
                self.judges[short(r["judge_entity"])] = name
                if r["role"] == "Assigned Judge":
                    self.judge[r["case"]] = short(r["judge_entity"])
            for r in rows(folder, "parties"):
                side[r["party"]], case_of[r["party"]] = r["side"], r["case"]
                self.party_counts[r["case"]][r["side"]] += 1
            for r in rows(folder, "lawyers"):
                s = side.get(r["party"])
                if s in ("initiating", "defendant"):
                    who = "counsel-" + short(r["counsel_entity"]) if r["counsel_entity"] else r["lawyer"]
                    self.lawyers[case_of[r["party"]]][s].append((r["lawyer"], who))
                    self.names[who] = r["name"]
            for r in rows(folder, "entry_labels"):
                labels[r["entry"]].add(short(r["label"]))
            for r in rows(folder, "entry_references"):
                refs[r["entry"]].append(r["refers_to"])
            for r in rows(folder, "docket_entries"):
                self.entries[r["case"]].append({"id": r["entry"], "seq": int(r["sequence"]), "adm": r["administrative_id"],
                                                "date": date.fromisoformat(r["date"]), "text": r["text"]})
        self.by_name = {n: j for j, n in self.judges.items()}
        for es in self.entries.values():
            es.sort(key=lambda e: e["seq"])
            for e in es:
                e["labels"], e["refs"] = labels[e["id"]], refs[e["id"]]

    def first_lawyer(self, case, side):
        found = sorted(self.lawyers[case][side])
        return found[0][1] if found else None


def ruled(entries, motion):
    """The entry deciding the motion: the first order or minute entry after it naming its docket number,
       then granted or denied (not as moot), and not deciding another motion that only names it (ABOUT)."""
    pattern = decision(motion)
    for e in entries:
        if e["seq"] > motion["seq"] and {"order", "minute_entry"} & e["labels"]:
            for m in pattern.finditer(e["text"]):
                lead, words = re.split(r"[.;]", e["text"][:m.start()])[-1], m.group(0)
                together = re.search(r"\bare\b", words) and BOTH.search(lead)
                if not A_COUNT.match(words) and (together or not ABOUT.search(lead)):
                    return {**e, "ruling": m.group(1).lower()}
    return None


def decision(motion):
    """The words deciding the motion, naming its docket number, then granted or denied (not as moot), the
       decision captured."""
    num = re.escape(motion["adm"])
    return re.compile(rf"(?<![\d/])\b{num}\b(?![/\d])[^.;]{{0,80}}?\b(?:is|are|be)\s+(?:hereby\s+)?"
                      rf"(granted|denied)(?!\s+as\s+moot)", re.I)


def motion_steps(entries, kind, prefix):
    """A motion of the kind, its response, its reply where the master has one, and its ruling, as READ:
       {step: entry}."""
    found = {}
    m = next((e for e in entries if {"motion", kind} <= e["labels"] and not BY_PLAINTIFF.search(e["text"])), None)
    if not m:
        return found
    found[prefix] = m
    resp = next((e for e in entries if m["id"] in e["refs"] and "response" in e["labels"]
                 and not REPLY.search(e["text"])), None)
    if resp:
        found[f"{prefix}-response"] = resp
    reply = next((e for e in entries if m["id"] in e["refs"] and REPLY.search(e["text"])), None)
    if reply and f"{prefix}-reply" in ORDER:
        found[f"{prefix}-reply"] = reply
    rule = ruled(entries, m)
    if rule:
        found[f"{prefix}-ruling"] = rule
    return found


def service(entries):
    """The first service the docket dates, its entry with the date served in place of the entry's own, and its manner,
       Summons or Waiver (the day a waiver's request was sent: the defence's 60 days run from it, FRCP 4(d)(3)); None
       where no return gives a date."""
    found = []
    for e in entries:
        if {"summons", "waiver"} & e["labels"] and RETURNED.search(e["text"]):
            m = DATED.search(re.split(r"answer\s+due", e["text"], flags=re.I)[0])
            if m:
                try:
                    day = date(int(m[3]), int(m[1]), int(m[2]))
                except ValueError:
                    continue
                if day <= e["date"]:                     # returned after it was made, else a slip in the entry
                    found.append({**e, "date": day, "manner": "Waiver" if "waiver" in e["labels"] else "Summons"})
    return min(found, key=lambda e: e["date"]) if found else None


def read_case(c, src, dropped):
    """A case's steps, {step: (date, agent)}, each as READ, those out of the rules' order dropped and counted, the
       decision at each ruling and the manner of service, None where none is dated."""
    entries = src.entries[c]
    found = {}
    e = next((e for e in entries if "complaint" in e["labels"]), None)
    if e is None and entries:
        e = entries[0]                                   # no entry labelled a complaint: the first stands in
        dropped["complaint: the first entry stands in"] += 1
    if e:
        found["complaint"] = e
    found |= motion_steps(entries, "motion_to_dismiss", "mtd")
    e = next((e for e in entries if "answer" in e["labels"]), None)
    if e:
        found["answer"] = e
    e = next((e for e in entries if "minute_entry" in e["labels"] and HELD.search(e["text"])), None)
    if e:
        found["settlement"] = e
    found |= motion_steps(entries, "motion_for_summary_judgment", "sj")
    end = date.fromisoformat(src.cases[c]["end_date"])
    e = service(entries)
    if e and "complaint" in found:
        filed = found["complaint"]["date"]
        after = [x["date"] for s, x in found.items() if s != "complaint" and x["date"] >= filed]
        if e["date"] < filed:
            dropped["serve: before the complaint"] += 1
        elif e["date"] > min(after, default=end):        # the service goes, not the stages it would put out of order
            dropped["serve: after a stage it comes before"] += 1
        else:
            found["serve"] = e

    prose = src.props[c].get("IdbProse") in ("1.0", "3.0")
    plaintiff, defence = src.first_lawyer(c, "initiating"), src.first_lawyer(c, "defendant")
    judge = src.judge.get(c)

    def agent(s, e):
        job = dict((s, j) for s, _, j in STEPS)[s]
        if job == "PA":
            return PRO_SE if prose and (s == "complaint" or not plaintiff) else plaintiff
        if job == "DA":
            return defence
        if job == "MJ":
            m = BEFORE_JUDGE.search(e["text"])
            if not m:
                return None
            name = m.group(1).strip()
            return src.by_name.get(name) or "judge-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        return judge

    steps = {}
    for s in ORDER:
        if s == "close":
            steps[s] = (end, judge)
            continue
        if s not in found:
            continue
        d = found[s]["date"]
        if d > end or any(d < steps[u][0] for u in latest(s, steps)):
            dropped[s] += 1                      # out of the rules' order: not taken as this stage
            continue
        motion = s.rsplit("-", 1)[0]
        if motion != s and motion not in steps:
            dropped[f"{s}: its motion not taken"] += 1   # read from the motion, so not taken without it
            continue
        steps[s] = (d, agent(s, found[s]))
    rulings = {s: found[s]["ruling"] for s in ("mtd-ruling", "sj-ruling") if s in steps}
    return steps, rulings, found["serve"]["manner"] if "serve" in steps else None


def latest(s, steps):
    """The steps the case reached that come straight before s, passing through those it skipped."""
    out = []
    for u in BEFORE[s]:
        out += [u] if u in steps else latest(u, steps)
    return out


def read_cases():
    src = Sources()
    dropped = Counter()
    cases = {}
    for c, r in sorted(src.cases.items()):
        p = src.props[c]
        if p.get("IdbJury") is None:                     # no record in the court's integrated database
            dropped["no integrated database record"] += 1
            continue
        steps, rulings, manner = read_case(c, src, dropped)
        cases[r["docket_id"].split(":", 1)[-1]] = {
            "steps": steps,
            "rulings": rulings,
            "manner": manner,
            "case type": src.case_type[c],
            "origin": "Removed" if p.get("IdbOrigin") == "2.0" else "Filed",
            "jury demand": JURY.get(p.get("IdbJury"), "None"),
            "pro se plaintiff": "Yes" if p.get("IdbProse") in ("1.0", "3.0") else "No",
            # the case's own makeup at filing (2026-11-27): its parties, a class action, the amount demanded
            # (thousands of dollars, 0 where none), the statute's sub-category
            "plaintiffs": src.party_counts[c]["initiating"],
            "defendants": src.party_counts[c]["defendant"],
            "class action": "Yes" if p.get("IdbClassact") in ("1", "1.0") else "No",
            "demanded": float(p.get("IdbDemanded") or 0),
            "sub-category": p.get("CaseSubCategoryText") or "None",
        }
    print(f"{len(cases)} cases; left out, stood in for, or steps dropped as out of the rules' order: {dict(dropped)}")
    return cases, src


def moves(cases):
    """Each move a case makes from a step it reached to the next it reached, past those it skipped."""
    found = set()
    for c in cases.values():
        for s in c["steps"]:
            found |= {(u, s) for u in latest(s, c["steps"])}
    return found


def derive():
    cases, src = read_cases()

    def name(a):
        if a == PRO_SE:
            return "Pro se plaintiff"
        if a in src.judges:
            return src.judges[a]
        if a.startswith("judge-"):
            return a[6:].replace("-", " ").title()
        return src.names.get(a, a)
    build(DATASET_ID, derive_process(moves(cases)), specification(SPECIFICATION), derive_selections(cases),
          derive_trace(cases), name, records=RECORDS)


def derive_process(made):
    """G: the steps in their jobs, and the arcs: those of the rules' order, each job's steps in turn, and each
       move a case makes past steps it skips into another job; within a job a case's skipped step passes the
       product on down the line, so no arc jumps one. An arc a case makes is from the data, one none makes
       reasoned."""
    job = {s: j for s, _, j in STEPS}
    rules = [(u, v) for u, v, _ in ARCS]
    rules += [m for m in job_chain(ORDER, job, [j for j, _ in JOBS]) if m not in rules]
    rank = lambda s: -1 if s is None else ORDER.index(s)
    extra = sorted({m for m in made - set(rules) if not same_job(job, *m)}, key=lambda m: (rank(m[0]), rank(m[1])))
    product = lambda u, v: next(p for a, b, p in ARCS if (a, b) == (u, v)) if u is None or v is None else PRODUCT[u]
    return {
        "jobs": [{"id": j, "name": name} for j, name in JOBS],
        "steps": [{"id": s, "name": name, "job": j} for s, name, j in STEPS],
        "arcs": [{"product": product(u, v), "src": u, "tgt": v, "basis": "data" if (u, v) in made else "reasoned"}
                 | ({"source": CITED[u, v]} if (u, v) in CITED else {}) for u, v in rules + extra],
        "metrics": METRICS,
    }


def derive_selections(cases):
    """Each case's selection: the resolution, with its descriptors, and the nodes of the steps its docket
       reached, in their groups."""
    selections = {}
    for i, c in cases.items():
        groups = defaultdict(list)
        for s in c["steps"]:
            if s in NODE:
                groups[GROUP[NODE[s]]].append(instance(i, NODE[s], {"manner": c["manner"]} if s == "serve" else None))
        selections[i] = instance(i, "resolution",
                                 {k: c[k] for k in CASE},
                                 [instance(i, g[0], children=groups[g[0]]) for g in SPECIFICATION[4] if groups[g[0]]])
    return selections


def derive_trace(cases):
    """One record per step reached: its duration, the days since the latest step before it the case
       reached (the complaint 0), dated by its entry, and who executed it; at a ruling, also whether the
       motion was granted or denied."""
    trace = []
    for i, c in cases.items():
        steps = c["steps"]
        for s in ORDER:
            if s in steps:
                d, who = steps[s]
                start = max((steps[u][0] for u in latest(s, steps)), default=d)
                trace.append(record(i, s, d.isoformat(), "duration", (d - start).days, [who] if who else None))
                if s in c["rulings"]:
                    trace.append(record(i, s, d.isoformat(), "ruling", c["rulings"][s], [who] if who else None))
    return trace


if __name__ == "__main__":
    derive()
