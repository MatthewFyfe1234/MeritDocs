# WAHIS: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script). SNN.md runs 2 tests (measures spreading between Veterinary services, trends) and finds the measures' shares look like changes in reporting, not practice; RESULTS.md covers the protocols' periods, the arcs, transfer between countries, the outbreaks nearby and floors. The outcome is an outbreak losing 25,000 birds or more; the steps are the control measures. The importer reads the outbreaks' dates, units, quantities and measures; the laboratories, the reports, the virus, the sources of infection and the measures not implemented are unread. The ideas below are those not yet covered.

## SNN

### Records' behaviour

- **Outbreaks revised.** 5,909 outbreaks (54%) were updated by a later report than the one creating them, and 6,747 (62%) carry a report's new numbers beside the totals: figures revised between reports. Whether revised outbreaks are those whose end or losses came late, and whether the forecast does worse on them, by country.
- **Approximate locations.** 3,809 outbreaks (35%) have an approximate location. The outbreaks-nearby descriptor rests on coordinates: rerun it with these dropped, and see whether its small gain holds.
- **How fast a country reports.** The lag from an outbreak's start to the report first listing it, by country: the timeliness of the records, and whether late reporters are those whose ends come too soon (RESULTS.md). Not testable on disk: events.json keeps only each event's latest report, so the creating report is dated for 159 of 10,948 outbreaks. Needs the report dates fetched (upstream).

### Contracts and deviation

- **Measures not implemented** (4% of outbreaks: stamping out 130, screening 66, zoning 66, disinfestation 59, disposal 57). A measure the protocol requires, reported as not done by the agent itself: deviation recorded. Set against the arcs: do outbreaks skipping a measure declare it, or leave it silent?

### Agents

- **Laboratories** (219 named on 1,110 tests: national 677, WOAH reference 191, often abroad). The agent of Confirm, which WAHIS otherwise leaves undated: a reference laboratory serving several countries is a shared resource, the commons across services. Thin as a time measure: a result date on 236 tests, a test linked to an outbreak on 21%.

### Context

- **Wild birds.** Measures on wild species in 1,441 of the events' 6,128 measures; events.json indexes 859 wild-bird HPAI events from 2017 beside the 794 poultry ones, their outbreaks not fetched. Wild-bird cases nearby in the weeks before, as the signal before a farm's outbreak and context for the large-loss outcome.
- **Source of infection.** Unknown on 528 events, contact with wild species on 71, new live animals 12, fomites 8: context the response could act on, thin beyond the first two.
- **Reason for the event.** Recurrence 461, first occurrence in a zone 42, new strain in the country 31: whether a first occurrence (an unprecedented case for that service) is forecast worse.
- **The virus.** Clade and lineage named on 897 outbreaks (8%; the field is filled on 54% but "-" on most), mostly 2.3.4.4b, Eurasian against reassortant North American, mainly Canada. The same work against a different strain, within Canada only.
- **Across borders.** Outbreaks nearby counted within the country against across the border: whether neighbours' outbreaks add to the forecast.

### Beyond forecast error

- **Screening.** Flag at confirmation the outbreaks forecast to lose 25,000 birds or more, against a flag from unit and species alone: the forecast as a triage of where to send help first.

### What it cannot test

- Any measure's time (all reported on one day); agents within a service; crews, cost, the farm's identity. Clusters: 11 only.

### Order

1. Outbreaks revised, and approximate locations against the nearby descriptor.
2. Measures not implemented, against the arcs.
3. Wild birds nearby, once fetched.
4. Laboratories as a shared resource.
5. The rest.

Largest gain upstream (not downloaded): each report's submission date from the WAHIS API (one call per report id), which dates every outbreak's first report and gives the reporting lag by country against WOAH's 24-hour rule for immediate notification, a contract term with a known deadline. Then the wild-bird events' outbreaks (and EFSA or FAO EMPRES-i detections); WAHIS's other diseases by the same API (African swine fever 732 events from 2017, foot and mouth 258), the same services under other protocols, for transfer between processes; national poultry density (FAO Gridded Livestock of the World) as context.

## SPD

RESULTS.md tests the outbreak's days against the baseline and the plain median, context, transfer between countries, criteria, allocation and contracts (the agent being the country's whole service, nothing to read), the learning curve, the arcs followed (the protocol's measures, skipped ones passing the product on), the times against the protocols' periods and the outbreaks nearby. No measure is dated, so the steps are untimed. Where an idea is above, only its SPD reading is given here.

### Derivation and deviation

- **A skip against a failure** (above, Measures not implemented): Derivation passes the product past a skipped step; here the record says whether the skip was the need's or a deviation. Whether outbreaks declaring one run longer than those silent on it.

### Materials

- **The quantity against its minimum.** Stamping out is applied on 8,047 outbreaks, 7,961 with the domestic flock's numbers: deaths, killed and slaughtered reach the susceptible on 7,913 and fall under 90% of it on 37 (wild species counted in, 7,966, 7,917 and 38). The protocol's minimum is the whole flock; the 37 as tells, few.

### Metrics beyond time

- **The birds lost** (deaths, killed, slaughtered) as a metric of the outbreak, forecast at r beside its days; the figures revised between reports (above, Outbreaks revised) read first.

### Eligibility and agents

- **An agent outside the service** (above, Laboratories): Confirm done by another organisation, a reference laboratory serving several countries. Thin as time, readable as who confirmed.

### Contract

- **The 24-hour rule upstream** (above, How fast a country reports): WOAH's term for immediate notification, against each report's submission date once fetched.

### What it cannot test

Agents within a service, the measures' times, self-selection, tools, materials beyond the flock, carbon, cost. Worth to SPD for a skip declared against a skip inferred, and a quantity against its minimum.

### Order

1. Measures not implemented, as deviation against skip.
2. The birds lost as an outcome.
3. The quantity against its minimum.

Largest gain upstream: as for SNN, the report dates from the WAHIS API, for the 24-hour term.
