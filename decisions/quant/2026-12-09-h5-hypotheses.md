Date: 2026-12-09
Session: quant
Decision: H2 to H5, the volatility benchmark of H3 / H4, and Q10 are rerun on ml's scores of 2026-12-09 (00:09). Those scores are built on the final events (decisions/quant/2026-12-09-events-final.md) and include Patrick Pouyanné. **H5: no conclusion** (V intervals overlap). **H2 and S- / S+ are not estimable** (no tone source; user decision of 2026-12-08).

## Inputs

- `processed/scores/scores.parquet`: 405 person-years, 2015-2023 (no test year), 64 persons, 43 companies.
- S- and S+ are empty. ml needs 30 signed events per window, and train + validation hold 14 negative and 4 positive events. So the published S scale is not computed.
- The test split stays closed: no score of 2024-2025 is read.

## H5: Jensen Huang vs Patrick Pouyanné (§11.5)

- Latest common year 2023. V = 8.53 % [6.15, 12.28] for Huang, 5.93 % [4.40, 7.32] for Pouyanné. **The intervals overlap, so there is no conclusion**, as the dossier rule says ("si les intervalles se chevauchent, on le dit").
- In every common year 2015-2023 Huang's point estimate is higher (7.2-8.8 % vs 4.6-6.3 %), but the intervals overlap every year. The closest years are 2018 (Huang low 6.23 vs Pouyanné high 6.42) and 2019 (5.88 vs 5.97).
- V tracks volatility (below), so part of the gap is Nvidia's volatility, not Huang.
- S- and S+: not estimable for both.

## H2: asymmetry S- / S+

Not estimable (n = 0 persons with both raw sensitivities). The cause is the missing tone source, not the method. The report says so, and the function is unchanged.

## H3 and H4 (V only), and the volatility benchmark (`benchmark_tests`)

**H3:**
- Founders have a higher V than other leaders (8.67 % vs 6.18 %, Mann-Whitney p < 0.001), and so do media leaders over control companies (7.28 % vs 4.40 %, p < 0.001).
- **Once the volatility rank is controlled, neither difference remains:** founder t = -0.13 (p = 0.90), media t = -0.20 (p = 0.85), against volatility t = 13.3.
- The gap V minus the volatility benchmark shows no founder or media effect either.

This is the conclusion of decisions/quant/2026-12-03-qr4-benchmark.md, unchanged.

**H4:**
- V is stable year to year (Spearman 0.95, 340 pairs), but the volatility benchmark is more stable still (0.97).
- At the 15 CEO successions, the year-to-year jump is larger than usual for V (p = 0.001) and for the gap V minus benchmark (p = 0.001).

## Q10: natural experiments vs ex ante V

- Clean sample: n = 8, Spearman 0.14 [-0.65, 1.00]. All cases: n = 12, -0.04 [-0.68, 0.69].
- The naive views score: 0.30 [-0.16, 0.65], n = 18.
- No evidence either way.

## Brian Niccol (data note 2026-12-08-data-panel-rebuild.md)

His English Wikipedia page did not exist before 2024-08-13, so his views before NE017 / NE018 are missing and the naive score is NaN. **Kept as missing, not set to 0.** The naive score measures attention, and a page that does not exist is no measurement. Reading it as zero attention would rank a newly appointed CEO as the least followed person, which is a statement the data cannot support.

## Outputs

`processed/validation/hypotheses_h2..h5.csv`, `benchmark_*.csv`, `natural_experiments*.csv`.

Why: planning request of 2026-12-09 (H5 PR after ml's scores; H2 and S- / S+ reported as not estimable); dossier §10.7, §11.2, §11.5.
