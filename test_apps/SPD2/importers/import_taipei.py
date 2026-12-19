"""Imports the Taipei buildings dataset: reads the city's building and occupancy permits, as published
(importers.fetch_cities taipei), and writes the model's JSON files.

Each building permit is a project, joined to the occupancy permit that names it. Its process is the one Taiwan's
Building Act sets (data/taipei/RATIONALE.md): the permit applied for and approved, the work started and the start
reported, the building built within the months the permit allows, and its occupancy approved. The specification is the building as permitted:
its size, site, district, structure and cost, what stands below ground, above it and on the roof, read from the
permit's list of floors, and the minor works beside it. The designer draws the building up for the application and the contractor builds it; both are numbered, their
names not kept in the model.

Usage:
    py -m importers.import_taipei        (re)import data/taipei/ from data/taipei/source/
"""

import re
from collections import Counter
from datetime import date

from business import DATA
from importers.common import build, cached, instance, number, numbered, record, records_as, specification

DATASET_ID = "taipei"
RECORDS = records_as("start", "days", 24)              # dated when the step began (the application, the permit and so on)
SOURCE = DATA / DATASET_ID / "source"
BUILDING = [SOURCE / "building-permits.xml", SOURCE / "building-permits-2026.xml"]
OCCUPANCY = [SOURCE / "occupancy-permits.xml", SOURCE / "occupancy-permits-2026.xml"]
CACHE = SOURCE / "extract.json"                  # the joined permits, so a re-import need not parse the files again

STEPS = [("apply", "Apply for permit", "DE", "Designer"),
         ("permit", "Approve permit", "CM", "Construction Management Office"),
         ("start", "Start work", "OW", "Owner"),
         ("build", "Build", "CO", "Contractor"),
         ("approve", "Approve occupancy", "CM", "Construction Management Office")]
# Each arc's product and the article of the Building Act it follows (data/taipei/source/SOURCES.md)
ARCS = [("Proposed building", None, "apply", "Building Act Art 13, 30"),
        ("Permit application", "apply", "permit", "Building Act Art 33"),
        ("Building permit", "permit", "start", "Building Act Art 54"),
        ("Work start reported", "start", "build", "Building Act Art 53, 54"),
        ("Completed building", "build", "approve", "Building Act Art 70, 71"),
        ("Occupancy permit", "approve", None, "Building Act Art 70, 73")]
METRICS = [{"name": "days", "kind": "numerical"}]       # days from the step's input arriving to its end

KIND = {"新建": "New build", "增建": "Extension", "修建": "Repair", "改建": "Alteration"}
# The structure, the first that fits: steel with reinforced concrete may be one composite (SRC) or both in the building
STRUCTURE = [("Light steel", r"輕型?鋼|輕鋼"), ("Steel reinforced concrete", r"鋼骨RC|鋼骨鋼筋|SRC"),
             ("Steel and reinforced concrete", r"(?=.*(?:鋼骨|鋼構|鋼架))(?=.*(?:RC|鋼筋))"), ("Steel", r"鋼骨|鋼構|鋼架"),
             ("Reinforced concrete", r"RC|鋼筋"), ("Brick", r"磚")]
# The land's zone by its broad type, the first that fits, of the source's 771 labels
ZONE = [("Residential", r"住"), ("Commercial", r"商"), ("Industrial", r"工|科技|產業"),
        ("Protected or farming", r"保護|農|風景|保存|行水|河川"), ("Public facility", r"用地|學校|公園|機關|道路|文教|醫|車站")]
# What each floor, or part of one, is for, the first that fits its stated use (or Taiwan's building use class)
USES = [("homes", r"住宅|H-?2|H-?1|宿舍|住戶|農舍"),
        ("parking and shelter", r"停車|防空|避難|車道|車位|車庫"),
        ("offices", r"事務所|辦公|G-?[12]"),
        ("shops and services", r"零售|批發|商業|商場|店|餐|飲食|旅館|金融|百貨|服務業|市場|展示|健身|娛樂|B-?[1-4]|G-?3"),
        ("public", r"學|教|幼|醫|診所|福利|圖書|體育|活動|文康|寺|廟|宗教|文化|美術|車站|捷運|機關|托|安養|博物|社區|"
                   r"D-?[1-5]|F-?[1-4]|E-?1|A-?[12]"),
        ("industry", r"工廠|廠房|倉|產業|作業|C-?[12]|工業|實驗|研發"),
        ("shared and plant", r"梯|機房|機械|機電|水箱|水塔|蓄水|電|門廳|走廊|走道|騎樓|管委|管理|廁|設備|陽台|露台|屋頂|通道|"
                             r"玄關|公共|共用|污水|雨水|中庭|空調|消防|儲|夾層|昇降|升降")]
OTHER = "other"
OWN = [u for u, _ in USES if u not in ("parking and shelter", "shared and plant")]   # what a building can be for
USE_LABEL = {"homes": "Homes", "offices": "Offices", "shops and services": "Shops and services", "public": "Public",
             "industry": "Industry"}
# What the permit's notes state of the site and the ground works, each 1 or 0. Only these wordings: most mentions of a
# method in the notes are standard conditions (top-down construction, precast drains), not what is built
NOTES = {"special structure": r"依申請特殊結構審查原則辦理", "diaphragm wall": r"擋土形式[：:]\s*[（(]?[^）)。，]*連續壁",
         "hillside": r"適用(?:臺北市|台北市)?山坡地(?:開發建築|保育利用)"}

# The district, from the plots' land sections (臺北市文山區華興段…), by the city's own romanisation (2026-12-18)
DISTRICTS = {"中正區": "Zhongzheng", "大同區": "Datong", "中山區": "Zhongshan", "松山區": "Songshan", "大安區": "Da'an",
             "萬華區": "Wanhua", "信義區": "Xinyi", "士林區": "Shilin", "北投區": "Beitou", "內湖區": "Neihu",
             "南港區": "Nangang", "文山區": "Wenshan"}
DESCRIPTORS = [("kind", "categorical"), ("structure", "categorical"), ("main use", "categorical"),
               ("public use", "categorical"), ("zoning", "categorical"), ("district", "categorical"),
               ("buildings", "numerical"), ("homes", "numerical"), ("building area", "numerical"),
               ("site area", "numerical"), ("cost", "numerical"), ("plots", "numerical"),
               ("months allowed", "numerical")] + [(n, "numerical") for n in NOTES]
# set when the permit is approved, so not known to that step; a plan to compare Build with, read by nothing
# (2026-12-18, as the parks' planned days; dataset.json's uses)
INFORMS = {"months allowed": ["build"]}
# The building's parts, each {descriptor: kind}; every part is Build's. The minor works (雜項工作物: fences, retaining
# walls, ramps and the like, each listed) are structures of their own beside the building (2026-12-18)
PARTS = {"basement": ("Basement", ["levels", "floor area", "parking area"]),
         "storeys": ("Storeys", ["levels", "floor area", "home area", "office and shop area"]),
         "roof": ("Roof structures", ["floor area"]),
         "minor": ("Minor works", ["items"])}

PERMIT = re.compile(r"(\d{2,3})\s*建\s*字第\s*(\d+)\s*號")     # a building permit: the year and number
FLOOR = re.compile(r"<樓層>(.*?)</樓層>", re.S)
# The day the application was first registered, given in the permit's notes: 首次掛號日期：《95》年《6》月《6》日
APPLIED = re.compile(r"首次掛號日期[：:]?\s*《?\s*(\d{2,3})\s*》?\s*年\s*《?\s*(\d{1,2})\s*》?\s*月\s*《?\s*(\d{1,2})")


def records(paths):
    """The permits of the files, each its XML as text."""
    return [x for p in paths
            for x in re.findall(r"<Data>(.*?)</Data>", p.read_text(encoding="utf-8-sig", errors="replace"), re.S)]


def field(r, name):
    m = re.search(rf"<{name}>(.*?)</{name}>", r, re.S)
    return m[1].strip() if m else ""


def permit(text):
    """The building permit's year and number, "96-404", None where it is no building permit's."""
    m = PERMIT.search(text)
    return f"{int(m[1])}-{int(m[2])}" if m else None


def day(text):
    """A date of the Republic of China's calendar, 0960528, as 2007-05-28; None where blank or no date."""
    m = re.match(r"0*(\d{2,3})(\d{2})(\d{2})$", text)
    try:
        return date(int(m[1]) + 1911, int(m[2]), int(m[3])).isoformat() if m else None
    except ValueError:
        return None


def applied(r):
    """The day the permit's application was first registered, None where its notes do not say."""
    m = APPLIED.search(r)
    return day(f"{int(m[1]):03d}{int(m[2]):02d}{int(m[3]):02d}") if m else None


def amount(text):
    """The first number in the text, None where there is none."""
    m = re.search(r"\d[\d,]*(?:\.\d+)?", text)
    return number(m[0].replace(",", "")) if m else None


def first(patterns, text, default):
    return next((k for k, p in patterns if re.search(p, text)), default)


def floors(r):
    """The permit's floors by part, {part: {descriptor: value}}, and the area by use: each floor listed once for each
       use on it, with that use's area. Below ground is the basement, 突出物 the roof's, the rest the storeys."""
    area = {p: Counter() for p in PARTS}
    for x in FLOOR.findall(r):
        where, use = x.split(",")[0], re.search(r"用途:(.*)$", x, re.S)
        a = re.search(r"面積:\s*(\d+(?:\.\d+)?)", x)
        part = "basement" if "地下" in where else "roof" if "突出" in where or "屋突" in where else "storeys"
        area[part][first(USES, use[1] if use else "", OTHER)] += float(a[1]) if a else 0
    levels = {"basement": amount(field(r, "地下層數")) or 0, "storeys": amount(field(r, "地上層數")) or 0}
    total = {p: round(sum(c.values()), 2) for p, c in area.items()}
    own = sum((area[p] for p in area), Counter())
    main = max(OWN, key=lambda u: own[u]) if any(own[u] for u in OWN) else None
    parts = {
        "basement": {"levels": levels["basement"], "floor area": total["basement"],
                     "parking area": round(area["basement"]["parking and shelter"], 2)},
        "storeys": {"levels": levels["storeys"], "floor area": total["storeys"],
                    "home area": round(area["storeys"]["homes"], 2),
                    "office and shop area": round(area["storeys"]["offices"] + area["storeys"]["shops and services"], 2)},
        "roof": {"floor area": total["roof"]}}
    return {p: v for p, v in parts.items() if any(v.values())}, USE_LABEL.get(main, "Other")


def read_permits():
    """The building permits joined to their occupancy permits, each a project's dates, contractor and building, and
       the count of those left out."""
    dropped, cases = Counter(), {}
    occupied = {}
    for r in records(OCCUPANCY):
        p = permit(field(r, "原核發執照"))
        if p is None:
            dropped["occupancy permit of no building permit"] += 1     # miscellaneous works, an older form of number
        else:
            occupied.setdefault(p, []).append(r)
    for r in records(BUILDING):
        p = permit(field(r, "執照號碼"))
        if p not in occupied:
            dropped["no occupancy permit"] += 1                         # not finished, lapsed, or not in the files
            continue
        if len(occupied[p]) > 1:
            dropped["occupied in phases"] += 1                          # several occupancy permits, no one completion
            continue
        o = occupied[p][0]
        when = {"applied": applied(r), "permit": day(field(r, "發照日期")), "start": day(field(o, "開工日期")),
                "built": day(field(o, "竣工日期")), "occupied": day(field(o, "發照日期"))}
        dates = list(when.values())
        if not all(dates):
            dropped["a date missing"] += 1
            continue
        if dates != sorted(dates):
            dropped["dates out of order"] += 1
            continue
        parts, main = floors(r)
        minor = len(re.findall("<說明>", field(r, "雜項工作物")))
        if minor:
            parts["minor"] = {"items": minor}
        section = re.search(r"<地段號>臺北市(\S{2,3}?區)", r)
        site = [amount(field(r, t)) for t in ("騎樓基地面積", "其他基地面積")]
        structure, notes = field(r, "構造種類"), " ".join(re.findall(r"<備註說明>(.*?)</備註說明>", r, re.S))
        allowed = re.search(r"(\d+)\s*個月", field(r, "建築期限"))
        values = {"kind": KIND.get(field(r, "建造類別"), "Other"), "structure": first(STRUCTURE, structure, "Other"),
                  "main use": main, "public use": "N" if "非供公眾" in structure else "Y" if "供公眾" in structure else "None",
                  "zoning": first(ZONE, field(r, "使用分區"), "Other"),"buildings": max(1, amount(field(r, "棟數")) or 1),
                  "homes": amount(field(r, "戶數")) or 0, "cost": amount(field(r, "工程金額")),
                  "building area": amount(field(r, "建築面積")),
                  "district": DISTRICTS.get(section[1]) if section else None,
                  "site area": round(sum(a or 0 for a in site), 2) if any(a is not None for a in site) else None,
                  "plots": len(re.findall("<地段號>", r)), "months allowed": int(allowed[1]) if allowed else None,
                  **{n: int(bool(re.search(x, notes))) for n, x in NOTES.items()}}
        cases[p] = {**when, "contractor": field(o, "承造人"),
                    "designer": re.sub(r"\s*[（(].*", "", field(r, "設計人") or field(o, "設計人")).strip(), "values": {k: v for k, v in values.items() if v is not None},
                    "parts": parts}
    return {"cases": cases, "dropped": dropped}


def between(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def derive():
    """The five steps in turn; each building with what its permit states, and a node for each part it has; a record
       of days for each step, the application naming its designer and the building its contractor. The application is
       recorded at 0 days on the day it was lodged: an event, as the design before it is not dated."""
    read = cached(CACHE, [*BUILDING, *OCCUPANCY], read_permits)
    cases = read["cases"]
    print(f"{len(cases)} buildings; left out: {read['dropped']}")
    who = numbered(sorted({c["contractor"] for c in cases.values() if c["contractor"]}), "c")
    drew = numbered(sorted({c["designer"] for c in cases.values() if c["designer"]}), "d")
    trace = []
    for p, c in cases.items():
        contractor = [who[c["contractor"]]] if c["contractor"] else None
        designer = [drew[c["designer"]]] if c["designer"] else None
        trace += [record(p, "apply", c["applied"], "days", 0, designer),
                  record(p, "permit", c["applied"], "days", between(c["applied"], c["permit"])),
                  record(p, "start", c["permit"], "days", between(c["permit"], c["start"])),
                  record(p, "build", c["start"], "days", between(c["start"], c["built"]), contractor),
                  record(p, "approve", c["built"], "days", between(c["built"], c["occupied"]))]
    jobs = {j: name for _, _, j, name in STEPS}
    build(DATASET_ID,
          {"jobs": [{"id": j, "name": name} for j, name in jobs.items()],
           "steps": [{"id": s, "name": name, "job": j} for s, name, j, _ in STEPS],
           "arcs": [{"product": p, "src": u, "tgt": v, "basis": "reasoned", "source": a} for p, u, v, a in ARCS],
           "metrics": METRICS},
          specification(("building", "Building", ["apply", "permit", "start", "build", "approve"],
                         [{"name": n, "kind": k, **({"steps": INFORMS[n]} if n in INFORMS else {})}
                          for n, k in DESCRIPTORS],
                         [(p, name, ["build"], [{"name": n, "kind": "numerical"} for n in names], [])
                          for p, (name, names) in PARTS.items()])),
          {p: instance(p, "building", c["values"], [instance(p, x, v) for x, v in c["parts"].items()])
           for p, c in cases.items()},
          trace, lambda a: f"{'Designer' if a[0] == 'd' else 'Contractor'} {a[1:]}", records=RECORDS)


if __name__ == "__main__":
    derive()
