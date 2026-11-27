"""Extracts from DSLIB's workbooks only what the DSLIB IT dataset uses, into one workbook, dslib-it-used.xlsx beside
this script, its tabs named as in the source: Baseline Schedule, the columns below for every project the importer
reads; and each project's last tracking period (the actuals the importer reads), under that period's own tab name
(TP2, TP3, ...), so a project appears in one of them. A Project column leads each tab. In the Baseline Schedule,
Original name is the name as the schedule writes it, Name the same with its synonym taken (SYNONYMS, below).

    py data/dslib-it/prospectingverify/extract_dslib.py"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import re
from datetime import datetime, timedelta

from openpyxl import Workbook

from business import DATA
from importers.xlsx import workbook

PROJECTS = ["C2015-10", "C2015-11", "C2015-12", "C2015-13", "C2015-14", "C2015-15", "C2015-16", "C2015-18",
            "C2015-19", "C2015-20", "C2015-21", "C2015-22", "C2015-23", "C2015-24"]
SCHEDULE = ["ID", "Name", "WBS", "Predecessors", "Duration", "Resource Demand"]
PERIOD = ["ID", "Actual Start", "Actual Duration", "Actual Cost"]

# Activity names that are synonyms across the projects, each taken as one name, matched lower-cased and spaced as
# one. Judged from the names and phases alone: the data does not say two activities are the same.
SYNONYMS = {
    "analysis - business analysis": "business analysis",
    "design - technical design": "technical design",
    "design - user interface design": "user interface design",
    "development - bugfixing": "bug fixing",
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
    "test ict": "ict test",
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
    # C2015-12's: its analysis done function by function, each at the one business analysis step; its test
    # preparation. Its "uat" is a milestone, no work recorded.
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


def readable(column, value):
    """A date column's Excel serial number as a date and time, a number as a number, other values as they are."""
    if column == "Actual Start" and value:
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
        sheets, rows = workbook(next((DATA / "dslib-it" / "source" / "Excel").glob(f"{code}*.xlsx")))
        for r in table(rows("Baseline Schedule"), 1, SCHEDULE):
            tabs["Baseline Schedule"].append([code, r[0], r[1], synonym(r[1])] + r[2:])
        last = [s for s in sheets if s.startswith("Project Control") or re.fullmatch(r"TP\d+", s)][-1]
        tabs.setdefault(last, [["Project"] + PERIOD])
        tabs[last] += [[code] + r for r in table(rows(last), 2, PERIOD)]
    book = Workbook()
    book.remove(book.active)
    for name in ["Baseline Schedule"] + sorted(t for t in tabs if t != "Baseline Schedule"):
        sheet = book.create_sheet(name)
        for r in tabs[name]:
            sheet.append(r)
    out = pathlib.Path(__file__).parent / "dslib-it-used.xlsx"
    book.save(out)
    print(f"{len(PROJECTS)} projects written to {out}, tabs: {', '.join(book.sheetnames)}")
