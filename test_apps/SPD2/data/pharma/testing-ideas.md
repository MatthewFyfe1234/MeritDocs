# Pharma: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-30 by script). No SNN part: no agent is named, neither operator nor press.

## SPD

RESULTS.md tests the batch against the baseline, the steps, the weekday and the campaign, transfer between products, the lots' results and the lot as context, waste, the changeover, the campaign's opening batch, forecasting during progress, the press's own count, the material's quantity against its minimum, deviations, working time and the running steps.

### Metrics beyond time

- **Quality as a metric.** On all 1,005 batches, unread: dissolution (minimum under 80% on 50, under 75% on 3), batch yield (under 95% on 14, median 98.5%), impurities (total 0.05% to 0.6%), hardness and tensile strength. The Scope's outcomes beside time, forecast at r, the rare failures kept.

### Materials

- **The material's certificate.** Each lot's laboratory tests (water, impurities, particle sizes, sieve, pH) on 238 API lots, 203 used by two or more batches; excipient lots 18, 22 and 17. A step's qualification includes a material's certificate: whether lots near their limits forecast worse quality, the certificate read as eligibility for the batch. RESULTS.md reads the lots' results as context on time; this reads them against quality.

### Control

- **Corrective action recorded.** Running speed changes a median 4 times a batch (0 to 121, from the series), and stops on 31% of readings; Process.csv summarises both per batch. The Control definition's corrective action, recorded: whether early corrections follow a deviation the forecast flagged, and foretell the quality result.

### Products and granularity

- **A step with an outcome and no time.** The coated tablets are tested apart from the cores, harder on all 1,005 batches: a coating step after the press, its product's metrics recorded, its time not. The press's product is not the terminal one, products granularity-relative.

### What it cannot test

Agents and their eligibility, contracts, self-selection, tools (the press unnamed), carbon. Worth to SPD for quality as a metric, materials with certificates, and control recorded.

### Order

1. Quality as a metric, forecast at r.
2. The material's certificate against quality.
3. Control as corrective action.
4. The coating step as a product without time.

Largest gain upstream: none known; the data is one manufacturer's release, with no operator or press records published.
