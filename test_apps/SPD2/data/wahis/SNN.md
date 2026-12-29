# WAHIS: tests for the SNN paper

One question each. Outbreaks of high pathogenicity avian influenza in poultry, 2017 to 2024; each handled by one Veterinary service (the source's agent, one for each country), the services standing in for organisations; the steps are the control measures applied. The outcome is an outbreak losing 25,000 birds or more. The model reads the country, the same thing as the service, so a service's effect against the forecast is near none by design; the ranking tests are left out. Results go below, each under its own ### heading.

## The tests

1. Practices spreading between Veterinary services: each control measure's share of outbreaks by year and by service; whether a service's change follows the others' lead, against shuffled services. Vaccination a known-answer innovation (France from late 2023).
2. Emergent trends: measures, days against forecast and large losses across the years.

The tests comparing steps by time (where improvement is needed, a step's cost, credit backwards) are left out: the source gives a duration for Report the outbreak over only, every other measure standing at 0 days.

## Results

Run 2026-12-16, on 10,756 outbreaks.

### 1. Practices spreading between Veterinary services

`py -m testing.diffusion.measure_diffusion wahis`: each measure's share of outbreaks by year, and whether a service's change follows the others' lead, over 82 service-years, against the services shuffled (200).

- No measure's spread stands out from chance: zones +0.44 (p 0.19), screening +0.47 (0.19), movement control +0.40 (0.22), quarantine +0.47 (0.33), tracing +0.36 (0.37), wildlife control +0.39 (0.42), surveillance outside the zones +0.43 (0.84), vaccination +0.01 (1.0).
- The five services listed (France, the United States, Hungary, Italy, Poland) mostly report a measure for nearly every outbreak of a year or for none, switching together across several measures (France's zones, tracing and movement control 82% in one year and 0% the next). That looks like a change in what is reported, so the shares cannot be read as practice.
- The known answer is missing: France's vaccination from late 2023 does not show (0%).

### 2. Emergent trends

`py -m testing.diffusion.trends wahis`, by year of the first record.

- Outbreaks losing 25,000 birds or more: 17% in 2020, 18% in 2021, 23%, 32%, 36%, 39% in 2025, 37% in 2026; rank correlation with the year +0.16 over 10,708 outbreaks. Which countries and farm sizes report changes over the years too, so not yet a worsening.
- Days against the forecast: no trend (−0.02).
