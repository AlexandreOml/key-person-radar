Date: 2026-11-29
Session: quant
Decision: Q8 placebos and Q9 robustness are run on the current real events (default thresholds) and read as a plumbing check only: 15 kept events, all neutral, one person with 3 or more events
- Inputs: processed/events/events.parquet of 2026-11-29 (26 shocks, 15 kept in train + validation, test empty; see 2026-11-29-real-events.md), code of origin/main at ae18e28. Defaults unchanged until the user chooses between a longer GDELT collection and shocks without news (2026-11-29-threshold-scan.md).
- Q8, `python -m kpr.validation.placebo` (processed/validation/placebo_events.parquet, placebo_summary.csv), CAR[0,2] of kept events, every sign neutral:

| placebo | n | mean | p_t |
|---|---|---|---|
| real events | 15 | +0.21 % | 0.65 |
| random_dates | 15 | -0.14 % | 0.87 |
| wrong_company | 13 | -0.43 % | 0.54 |
| time_reversal (J-10..J-8) | 15 | -0.81 % | 0.12 |

  No placebo shows an effect, but neither do the real events, so the placebos cannot yet separate signal from noise. unrelated_people is not run: no panel of unrelated celebrities exists in KPR_DATA_DIR.
- Q9, `python -m kpr.validation.robustness --score mean_abs_car` (processed/validation/robustness.csv, robustness_scores.csv): the rank correlation of person scores is undefined in every variant, because only one person (Warren Buffett) has 3 or more kept events (2 without the earnings filter); the `sensitivity` score is empty (it needs tone). The FF3 variant runs on the real ff_factors with no code change (15 kept, as the reference).
- To still read the variants, the event-level agreement of CAR[0,2] with the reference on common events (processed/validation/robustness_event_level.csv, ad hoc, not a committed command):

| variant | kept | mean CAR | p_t | Pearson vs ref | Spearman vs ref |
|---|---|---|---|---|---|
| reference | 15 | +0.21 % | 0.65 | 1 | 1 |
| z_wiki 2.5 / 4 | 18 / 10 | +0.34 % / +0.16 % | 0.39 / 0.80 | 1 | 1 |
| window [0,1] | 15 | -0.07 % | 0.87 | 0.94 | 0.85 |
| window [0,5] | 15 | +1.68 % | 0.011 | 0.73 | 0.70 |
| window [-1,1] | 15 | -0.30 % | 0.68 | 0.45 | 0.59 |
| market-adjusted | 15 | +0.49 % | 0.34 | 0.96 | 0.88 |
| FF3 | 15 | +0.18 % | 0.66 | 0.93 | 0.94 |
| earnings 0 / 2 / none | 19 / 15 / 23 | -0.61 % / +0.21 % / -1.04 % | 0.34 / 0.65 / 0.15 | 1 | 1 |

  The abnormal-return model barely matters (FF3 and market-adjusted agree with the market model at 0.93-0.96). The [0,5] window gives the only nominal p < 0.05, on 15 events and among 11 variants, so it is not read as an effect.
- Everything is re-run as soon as quant.yaml or the panel changes; none of these numbers goes to docs/final as a result.
Why: request of 2026-11-29 relayed by the planning session (run Q8 and Q9 on the current events, stating that the sample is small); dossier §11.3 and §11.4.
