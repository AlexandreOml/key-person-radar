Date: 2026-12-08
Session: quant
Decision: the main SCAR result is re-measured by `kpr.validation.scar_robustness` (company bootstrap, windows [0,1], [0,2], [0,5], train + validation only) after a fix of the random-date placebo, which drew 211 of its 1,240 dates in the test period. The real-vs-random-dates gap survives: mean |SCAR[0,2]| per company 0.84 vs 0.72, gap 0.13, 95 % company-bootstrap CI [0.04, 0.21]. It is an association, not evidence that the person causes the move.

## What was wrong

- `placebo.random_dates` drew calm days over the whole panel, 2024-2025 included: 211 of the 1,240 random dates of processed/validation/placebo_events.parquet (2026-11-29) fell in the test split or in the 10-session gap before it. The published 0.74 (decisions/quant/2026-11-30-scar-variant.md) used them, so the test period leaked into the placebo side. `unrelated_people` stopped at 2023-12-31 but ignored the gap (10 events whose CAR window reached 2024).
- The shock side was clean: the 1,240 real events were the kept train + validation events (931 + 309, last J0 2023-12-13).
- The published p = 0.006 was a one-sided paired Wilcoxon (real above placebo); the two-sided value is 0.012. The module reports both.

## Fix

- `placebo.open_period(dates, params)`: from the start of the training split to `gap_sessions` business days before the test starts (the boundary rule of `splits.boundary_gap`). `random_dates` draws only there; `unrelated_people` uses the same rule. So even CAR[0,5] reads no 2024-2025 return.
- `scar_robustness.open_placebos` drops any placebo event outside the open period again, as a guard on stored placebo files.

## Method

- SCAR[a,b] = CAR[a,b] / (sigma x sqrt(b - a + 1)), market model refitted at each J0 (quant.yaml), events with fewer than 120 estimation days dropped (§7.4).
- Per company present on both sides: mean |SCAR| of real events minus mean |SCAR| of placebo events. Statistic = mean of that gap over companies (the published comparison), plus the pooled gap (all events of the companies together).
- 95 % CI by company bootstrap: companies drawn with replacement (10,000 draws, seed 2026), both statistics recomputed; percentile interval. The events of one company are not independent; this is the reason for resampling companies rather than events.
- Placebos: random_dates (headline comparison), unrelated celebrities, wrong company. time_reversal reads J-10..J-8 and is left out.

## Results, one change at a time (real vs random dates)

| line | what changes | companies / real / placebo events | window | real | placebo | gap [95 % CI, company bootstrap] | Wilcoxon p, one-sided (two-sided) |
|---|---|---|---|---|---|---|---|
| A | published (old draws, test dates in) | 41 / 1240 / 1187 | [0,2] | 0.843 | 0.740 | 0.103 [0.013, 0.188] | 0.006 (0.012) |
| B | placebo fix alone: same events, same draws, test-period draws removed | 41 / 1240 / 978 | [0,1] | 0.857 | 0.683 | 0.174 [0.082, 0.265] | 0.0001 (0.0002) |
| B | | 41 / 1240 / 978 | **[0,2]** | **0.843** | **0.718** | **0.126 [0.042, 0.209]** | **0.002 (0.003)** |
| B | | 41 / 1229 / 966 | [0,5] | 0.833 | 0.728 | 0.105 [0.016, 0.192] | 0.006 (0.013) |
| C | new draw with the fixed generator, same events | 41 / 1240 / 1180 | [0,1] | 0.857 | 0.743 | 0.113 [0.007, 0.218] | 0.024 (0.048) |
| C | | 41 / 1240 / 1180 | [0,2] | 0.843 | 0.736 | 0.107 [0.022, 0.190] | 0.004 (0.008) |
| C | | 41 / 1229 / 1167 | [0,5] | 0.833 | 0.740 | 0.093 [0.018, 0.171] | 0.013 (0.027) |
| D | events rebuilt on the panel of data PR #83 (Pouyanne, Armstrong, missing views no longer 0), new draw | 43 / 1285 / 1219 | [0,1] | 0.860 | 0.752 | 0.108 [0.017, 0.202] | 0.042 (0.083) |
| D | | 43 / 1285 / 1219 | [0,2] | 0.851 | 0.731 | 0.121 [0.045, 0.200] | 0.006 (0.012) |
| D | | 43 / 1273 / 1212 | [0,5] | 0.844 | 0.708 | 0.136 [0.070, 0.208] | 0.0005 (0.001) |

- **Headline figure from now on: line B, [0,2]** (same event sample as the scores and the app, only the placebo leak removed): 0.84 vs 0.72, gap 0.13 [0.04, 0.21]. Written to processed/validation/scar_robustness.csv by the default command. Removing the test-period draws widened the gap: those 211 dates had larger |SCAR| than the rest.
- **Draw-to-draw variation** (not inside the bootstrap CI, which holds the placebo draw fixed): 20 seeds of the fixed generator on the line-C setup. [0,2]: placebo mean 0.654-0.744 (average 0.709), gap 0.099-0.189, one-sided p at most 0.007, CI lower bound at or below 0 in 1 draw of 20. [0,1]: 1 of 20. [0,5]: 4 of 20 (gap 0.024-0.158).
- **Other placebos** (line B, [0,2]): unrelated celebrities 0.684, gap 0.159 [0.070, 0.249]; wrong company 0.725, gap 0.119 [0.028, 0.212]. At [0,5] the gap with both falls inside noise (celebrities 0.082 [0.002, 0.160], wrong company 0.048 [-0.024, 0.121]); on the D panel, celebrities at [0,2] touch zero (0.102 [-0.004, 0.198]).
- **Pooled gap** (all events together, line B, random dates): 0.130 [0.044, 0.217] at [0,1], 0.103 [0.026, 0.182] at [0,2], 0.072 [-0.002, 0.150] at [0,5]. Pooling gives more weight to companies with many events and gives the same direction, with a smaller gap.

## Reading

- The excess abnormal movement on a key person's attention shock, net of each stock's volatility, survives the placebo fix, the company bootstrap and the panel rebuild at [0,1] and [0,2]. It is strongest in the first two sessions. Over [0,5] it is less stable: it depends on the draw and on the placebo, and it disappears against the wrong-company placebo.
- **Association, not causation.** The shocks are attention-only (no news condition): a spike can carry company news. Real events are filtered (earnings, extreme market, company-dominant) and placebos are not. p-values are nominal (3 windows x 3 placebos x 4 lines).
- Line D only previews #83: those events are written to the scratchpad, not to processed/events. When #83 is merged, events and placebos are rerun (task H2/H5), and this command gives the figure on the new sample.

Why: user request of 2026-12-08 (robustness of the main result) and the planning session's points (one change at a time, CI by company, both sides train + validation); dossier §7.5, §9.5, §11.3, §11.4.
