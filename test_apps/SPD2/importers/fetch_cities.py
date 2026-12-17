"""Fetches the raw tables of five public datasets into data/<id>/source/, as published: Taipei's building and occupancy
permits (taipei), New York's parks capital projects and the parks' assets (nyc-parks), New York's tree work
(nyc-trees), Washington State's public works, each firm's filings before and after (washington), and Cincinnati's
vehicle repairs (cincinnati-fleet). A table already fetched whole is left; one cut short is fetched again. Each is
checked: Taipei's by its closing tag, as its portal has sent the files short, the rest by rows against the portal's
count.

Personal details are never asked for, as the model has no use for them: of the tree service requests, the caller, the
address and the free text; of Washington's filings, the contacts, phones, emails, addresses and who filed the form.

   py -m importers.fetch_cities [<dataset> ...]     all by default"""

import csv
import json
import sys
import time
import urllib.parse
import urllib.request

from business import DATA

TRIES = 6
TAIPEI = "https://data.taipei/api/dataset/{}/resource/{}/download"
PERMITS = {
    "building-permits": ("e20ea68e-c79d-4882-a2f9-2f3eeb45384b", "2d9396af-863b-496a-9893-0d2f2a8d8b71"),     # to 2025
    "building-permits-2026": ("d8834353-ff8e-4a6c-9730-a4d3541f2669", "43624c8e-c768-4b3c-93c4-595f5af7a9cb"),
    "occupancy-permits": ("c876ff02-af2e-4eb8-bd33-d444f5052733", "0f3f9675-8356-4f1a-9908-1ce8892012fa"),    # to 2025
    "occupancy-permits-2026": ("0816f991-e6c8-4da0-a789-d022fee1462b", "74a8b311-906e-44c4-91fb-7f413842d4e1"),
}
# The portal each dataset's tables are on
PORTAL = {"nyc-parks": "data.cityofnewyork.us", "nyc-trees": "data.cityofnewyork.us",
          "washington": "data.wa.gov", "cincinnati-fleet": "data.cincinnati-oh.gov"}
# {dataset: {table: (id, the columns asked for, None for all)}}; shapes are left out, as large and not read
TABLES = {
    "washington": {
        "projects": ("qp8s-a5uf", None),
        "intents": ("t9je-9qwa", "intent_id,project_id,agencyname,prime_company_name,prime_ubi_number,bid_due_date,"
                                 "cntrct_award_dt,contractname,contractnumber,projectlocation,amount,"
                                 "application_received_date,city,anysubcontractor,anyapprentices,cntrct_amt,"
                                 "time_matr_flg,allworksubcontracted,owner_operatorsworked,numberofowner_operatorworked,"
                                 "yourcompanyemployeesworked,ubi,companyname,hiringcomapanyubi,hiringcompanyname,"
                                 "expected_start_dt,primeintent"),
        "intent-trades": ("h95x-vpyj", None),
        "affidavits": ("9ncw-tqjn", "id,project_id,agencyname,primecompany,primeubi,bidduedate,awarddate,contractname,"
                                    "contractnumber,projectlocation,amount,intent,formreceiveddate,city,"
                                    "projectcompletiondate,contractamount,owner_operatorsworked,"
                                    "numberofowner_operatorworked,allworksubcontracted,anysubcontractor,"
                                    "yourcompanyemployeesworked,anyapprentices,_apprentice_utilization,ubi,name,"
                                    "workstartdate,prime_sintentnumber"),
        "affidavit-trades": ("pcn2-jime", None),
    },
    "cincinnati-fleet": {"work-orders": ("2a8x-bxjm", None)},
    "nyc-parks": {
        "capital-projects": ("4hcv-tc5r", None),
        "properties": ("enfh-gkve", "gispropnum,omppropid,name311,signname,typecategory,subcategory,class,acres,borough,"
                                    "jurisdiction,retired,pip_ratable,waterfront"),
        "athletic-facilities": ("qnem-b8re", None),
        "structures": ("n8q6-i44s", None),
        "inspected-features": ("86a8-pqby", None),
        "inspections": ("yg3y-7juh", None),
    },
    "nyc-trees": {
        "work-orders": ("bdjm-n7q4", None),
        "tasks": ("45sb-srb5", None),
        "contract-work": ("kcfe-uypz", None),
        "inspections": ("4pt5-3vv4", None),
        "risk-assessments": ("259a-b6s7", None),
        "trees": ("hn5i-inap", None),
        "planting-spaces": ("82zj-84is", None),
        "service-requests": ("mu46-p9is", "globalid,srcategory,srtype,srpriority,srsource,srstatus,srresolution,"
                                          "boroughcode,communityboard,servicerequestparentglobalid,initiateddate,"
                                          "closeddate,createddate,updateddate,descriptor1,complainttype"),
    },
}
SHAPES = {"geometry", "multipolygon", "the_geom", "location", "shape", "polygon", "point"}


def opened(url, timeout=120):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=timeout)


def asked(url):
    """The url's JSON, tried again where the portal drops or stalls."""
    for n in range(TRIES):
        try:
            with opened(url) as r:
                return json.load(r)
        except Exception as e:
            print(f"  {type(e).__name__} on {url[:80]}, try {n + 1}", flush=True)
            time.sleep(10 * (n + 1))
    raise SystemExit(f"FAILED {url}")


def download(url, path, whole):
    """The url's file at path, tried until whole(path) says it is complete; kept as .part until then."""
    part = path.with_name(path.name + ".part")
    for n in range(TRIES):
        try:
            got, shown = 0, 0
            with opened(url) as r, open(part, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
                    got += len(chunk)
                    if got - shown >= 50 << 20:
                        shown = got
                        print(f"  {path.name}: {got >> 20} MB", flush=True)
            if whole(part):
                part.replace(path)
                print(f"{path.parent.parent.name}/{path.name}: {got / (1 << 20):.1f} MB", flush=True)
                return True
            print(f"  {path.name}: cut short at {got / (1 << 20):.1f} MB, try {n + 1}", flush=True)
        except Exception as e:                           # the portals drop long downloads: tried again
            print(f"  {path.name}: {type(e).__name__} {e}, try {n + 1}", flush=True)
        time.sleep(10 * (n + 1))
    print(f"FAILED {path.parent.parent.name}/{path.name}", flush=True)
    return False


def closed(path):
    """Whether the XML file ends with its closing tag."""
    with open(path, "rb") as f:
        f.seek(max(0, path.stat().st_size - 200))
        return b"</Datas>" in f.read()


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return sum(1 for _ in csv.reader(f)) - 1


def fetch(dataset):
    folder = DATA / dataset / "source"
    folder.mkdir(parents=True, exist_ok=True)
    if dataset == "taipei":
        return all([(folder / f"{name}.xml").is_file() or download(TAIPEI.format(*ids), folder / f"{name}.xml", closed)
                    for name, ids in PERMITS.items()])
    done = []
    for name, (id, columns) in TABLES[dataset].items():
        path = folder / f"{name}.csv"
        if path.is_file():
            continue
        portal = f"https://{PORTAL[dataset]}"
        count = int(next(iter(asked(f"{portal}/resource/{id}.json?$select=count(*)")[0].values())))
        if columns is None:
            columns = ",".join(c["fieldName"] for c in asked(f"{portal}/api/views/{id}.json")["columns"]
                               if not c["fieldName"].startswith(":@") and c["fieldName"] not in SHAPES)
        query = urllib.parse.urlencode({"$select": columns, "$limit": count + 100000, "$order": ":id"})
        done.append(download(f"{portal}/resource/{id}.csv?{query}", path, lambda p, n=count: rows(p) >= n))
    return all(done)


if __name__ == "__main__":
    wanted = sys.argv[1:] or ["taipei", *TABLES]
    print("all fetched" if all([fetch(d) for d in wanted]) else "some failed: run again for those", flush=True)
