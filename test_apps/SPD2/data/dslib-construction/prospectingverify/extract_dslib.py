"""Extracts from DSLIB's workbooks only what the DSLIB construction dataset uses, into one workbook,
dslib-construction-used.xlsx beside this script, its tabs named as in the source: Baseline Schedule, the columns below
for every house the importer reads; each tracking period (Project Control - TP1, ...), its actuals and earned value
(the importer reads the last, the periods test every one); and Tracking Overview, the actual cost and cost forecasts
(the periods test). A Project column leads each tab. In the Baseline Schedule, Original name is the name as the
schedule writes it, Name the same with its synonym taken (SYNONYMS, below).

    py data/dslib-construction/prospectingverify/extract_dslib.py"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import re
from datetime import datetime, timedelta

from openpyxl import Workbook

from business import DATA
from importers.xlsx import workbook

PROJECTS = [f"C2016-{n}" for n in range(11, 27)]
SCHEDULE = ["ID", "Name", "WBS", "Predecessors", "Total Cost"]
PERIOD = ["ID", "Total Cost", "Actual Start", "Actual Duration", "Actual Cost", "Earned Value (EV)"]
OVERVIEW = ["Name", "Status date", "Actual Cost (AC)", "EAC (PF=1)", "EAC (PF=CPI)", "EAC (PF=SCI(t))",
            "EAC (PF=0.8*CPI+0.2*SPI(t))"]

# The single houses' activities, each taken as one of the estate's (judged from the names and phases: a house's
# rough-in, "leidingen", as phase 1), or as a step of the houses' own; spelling variants taken together. Matched
# lower-cased and spaced as one.
SYNONYMS = {
    "binnendeuren/uitbekleding": "binnenschrijnwerk", "binnendeuren/uitbekledingen": "binnenschrijnwerk",
    "buisbek/zoldluik/platen zold/stijl": "binnenschrijnwerk", "karwei binnenschrijnwerk": "binnenschrijnwerk",
    "chapes": "chape", "chapes/uitvullingen": "chape", "keuken (laminaat, kasten)": "keuken",
    "plakwerken": "f1 pleister", "voorbereiding+gyplat": "f1 pleister", "tegelwerken": "vloerwerken",
    "trap": "trappen", "karweiploeg": "karweien",
    "afwerken cv/wp": "afw san/cv", "afwerken sanitair": "afw san/cv", "bad en douche": "afw san/cv",
    "bad &amp; douche": "afw san/cv", "afwerken electro": "afw elektr", "verlichting": "afw elektr",
    "programmatie domotica": "afw elektr", "afwerken ventilatie": "afw ventilatie",
    "leidingen electro": "f1 elektr", "leidingen san/cv/wp": "f1 san/cv", "leidingen san/wp/cv": "f1 san/cv",
    "leidingen vent": "f1 ventilatie", "leidingen ventilatie": "f1 ventilatie",
    "leidingen vloerverwarming": "vloerverwarming", "diepsondering, bron en aansluiting": "aansluiting water",
    "betonplexplaten": "voorbereiding technieken", "uzl": "voorbereiding technieken",
    "slijpen technieken / boringen": "voorbereiding technieken", "slijpen technieken/boringen": "voorbereiding technieken",
    "pv panelen": "zonne-energie", "zonneboiler": "zonne-energie", "zonnepanelen": "zonne-energie",
    "rest": "karweien",
}


def readable(column, value):
    """A date column's Excel serial number as a date and time, a number as a number, other values as they are."""
    if column in ("Actual Start", "Status date") and value:
        return (datetime(1899, 12, 30) + timedelta(minutes=round(float(value) * 1440))).strftime("%Y-%m-%d %H:%M")
    if column in ("Name", "WBS", "Predecessors"):                  # codes, kept as text (WBS 1.10 is not 1.1)
        return value
    try:
        n = float(value)
        return int(n) if n.is_integer() else n
    except (TypeError, ValueError):
        return value


def table(rows, header_row, columns):
    """The rows below the header row, as lists of the columns named."""
    header = [str(h).strip() if h is not None else "" for h in rows[header_row]]
    at = [header.index(c) for c in columns]
    return [[readable(c, r[i] if i < len(r) else None) for c, i in zip(columns, at)]
            for r in rows[header_row + 1:] if r and r[0]]


def synonym(name):
    """The name its synonym takes, else the name as written."""
    return SYNONYMS.get(" ".join(str(name).lower().split()), name)


if __name__ == "__main__":
    tabs = {"Baseline Schedule": [["Project", "ID", "Original name"] + SCHEDULE[1:]]}
    for code in PROJECTS:
        sheets, rows = workbook(next((DATA / "dslib-construction" / "source" / "Excel").glob(f"{code}*.xlsx")))
        for r in table(rows("Baseline Schedule"), 1, SCHEDULE):
            tabs["Baseline Schedule"].append([code, r[0], r[1], synonym(r[1])] + r[2:])
        for s in [s for s in sheets if s.startswith("Project Control") or re.fullmatch(r"TP\d+", s)]:
            tabs.setdefault(s, [["Project"] + PERIOD])
            tabs[s] += [[code] + r for r in table(rows(s), 2, PERIOD)]
        tabs.setdefault("Tracking Overview", [["Project"] + OVERVIEW])
        tabs["Tracking Overview"] += [[code] + r for r in table(rows("Tracking Overview"), 1, OVERVIEW)]
    book = Workbook()
    book.remove(book.active)
    periods = sorted(t for t in tabs if t not in ("Baseline Schedule", "Tracking Overview"))
    for name in ["Baseline Schedule"] + periods + ["Tracking Overview"]:
        sheet = book.create_sheet(name)
        for r in tabs[name]:
            sheet.append(r)
    out = pathlib.Path(__file__).parent / "dslib-construction-used.xlsx"
    book.save(out)
    print(f"{len(PROJECTS)} projects written to {out}, tabs: {', '.join(book.sheetnames)}")
