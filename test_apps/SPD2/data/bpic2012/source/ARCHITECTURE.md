# BPIC 2012 source: architecture

A Dutch bank's loan and overdraft applications, 13,087 applications and 262,200 events, 1 October 2011 to 14 March 2012, read by importers/import_bpic2012.py. One XES log, gzipped. Profiled 2026-12-29.

## Joins

- One file: each trace an application, its events in it.

## Files

- **BPI_Challenge_2012.xes.gz**: per application, concept:name, REG_DATE, AMOUNT_REQ (median 10,000, 0 to 99,999); per event, concept:name, lifecycle:transition, time:timestamp, org:resource (missing on 18,010 events). Read: the application's id and amount; the W_ events' name, transition, time and resource.
- **DATA.xml**: the 4TU record's metadata (DOI, counts, global attributes). Not read.

## Events

- A_ (the application's states, COMPLETE only): SUBMITTED and PARTLYSUBMITTED 13,087 (all by resource 112, the system), PREACCEPTED 7,367 (4,852 by the system), ACCEPTED 5,113, FINALIZED 5,015, APPROVED, REGISTERED and ACTIVATED 2,246, DECLINED 7,635 (3,429 by the system), CANCELLED 2,807 (1,004 by the system). Not read.
- O_ (the offers, COMPLETE only): CREATED, SELECTED and SENT 7,030, SENT_BACK 3,454 (a median 189 hours after sending), ACCEPTED 2,243, DECLINED 802, CANCELLED 3,655. Not read.
- W_ (the work items, SCHEDULE, START, COMPLETE): leads 4,771 / 5,897 / 5,898, completing the application 7,371 / 23,512 / 23,967, offers' follow-up 6,634 / 22,406 / 22,976, validation 5,023 / 7,891 / 7,895, incomplete files 2,383 / 11,400 / 11,407. Read. Fraud check 124 / 270 / 270, and changing contract details 12 scheduled, never started: not read.

## Values to know

- 68 resources named (69 with the blank); 112 is the system: it schedules 9,658 work items and starts none.
- A work item's first START is by someone other than whoever scheduled it on 20,669 of 26,233: staff take items from a queue.
- Each application ends activated (2,246), declined (7,635) or cancelled (2,807); 399 open at the log's end.
- Offers created per application: none 8,072, one 3,577, two 1,027, three or more 411.
- Timestamps carry +01:00 or +02:00 (the clock change on 30 October 2011).
