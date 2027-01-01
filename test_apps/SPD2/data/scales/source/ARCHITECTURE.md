# SCALES source: architecture

Six folders of tables, data/scales/ilnd-<type>-2015-closed/, one per case type, pulled from the SCALES knowledge graph by query (README.md); read by importers/import_scales.py. Closed civil cases of the Northern District of Illinois filed from 2015: 15,036 cases. Profiled 2026-12-29, the six folders together.

## Joins

- case: every table but lawyers; lawyers by party. Docket entries by entry id in entry_labels and entry_references (entry → the earlier entry it refers to).
- Across cases: judge_entity (57 judges), counsel_entity (14,420 lawyers), firm_entity (on 50% of lawyer rows); parties by name only.

## Tables

- **cases** (15,036): type (consumer credit 4,110, ERISA 2,595, other civil rights 2,485, employment 2,169, contract 1,991, FLSA 1,686), jurisdiction, start and end date, statute. Read.
- **case_properties** (690,038, long form, 51 properties): the FJC Integrated Database fields: disposition (settled 6,532, voluntarily dismissed 3,411), procedural progress, judgment for whom (plaintiff 1,287, defendant 772), nature of judgment, amount received (0 on 96%), demanded, class action, jury, pro se, in forma pauperis, arbitration, origin. Read: the descriptors at filing (origin, jury, pro se, plaintiffs, defendants, class action, demanded).
- **case_labels** (231,608, 74 labels): which events a case holds.
- **docket_entries** (539,661): date and text of each entry. Read: through the labels, for the steps; the text for service dates and rulings.
- **entry_labels** (680,664 on 398,095 entries, 74 labels): minute entry 140,595, notice 75,364, motion 59,998, extension 16,321, response 15,632, answer 12,567, settlement 12,317, judgment 2,811, appeal notice 1,420, trial 333, error 699. Read: the steps' labels.
- **entry_references** (190,754): entry to the entry it answers. Read: responses, replies and rulings to their motions.
- **judges** (15,501): assigned 15,021, referred 480; disambiguated. Read.
- **parties** (63,298): side, role (defendant 34,813, plaintiff 25,911, counter-claimants, third parties), name (individuals anonymised; organisations named: City of Chicago 444 cases). Read: counts.
- **lawyers** (127,639): relation (initiating, defence), name, counsel and firm, disambiguated. Read: lawyers as agents; firms not.

## Values to know

- The FJC codes: disposition 12 voluntarily dismissed, 13 settled, 14 dismissed other, 6 judgment on motion before trial, 4 default, 2 want of prosecution (FJC civil codebook, the scheme of SY86-87, said to continue from 1988; the 1988-forward codebook not read). Counts from the docket text below are by pattern and approximate.
- The docket text holds what the labels do not: dates set by the court (about 19,000 entries), extensions (46,171 mention one), a hearing, conference or date stricken (33,874) or a motion (15,734), status hearings (91,092), the 2020 general orders suspending deadlines (5,333).
