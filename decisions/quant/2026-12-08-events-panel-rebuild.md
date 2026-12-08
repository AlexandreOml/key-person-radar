Date: 2026-12-08
Session: quant
Decision: events, Q7, Q8 placebos, Q9 and the SCAR robustness are rerun on the panel rebuilt by data (#83: Pouyanne and Armstrong in, missing pageviews no longer read as 0) and on the earnings table with Kering (#86). The SCAR result weakens on this sample: real vs random dates, mean |SCAR[0,2]| per company 0.85 vs 0.74, gap 0.11 (95 % CI [0.03, 0.20]), two-sided Wilcoxon p = 0.03 (was 0.003 on the 2026-11-29 events).

## Events (`python -m kpr.build.events`, quant.yaml unchanged)

| | 2026-11-29 events | rebuilt panel |
|---|---|---|
| shocks | 2,190 | 2,271 |
| kept | 1,579 | 1,634 |
| train / validation / test / reserved | 931 / 309 / 334 / 5 | 957 / 325 / 348 / 4 |
| persons / companies kept | 68 / 42 | 69 / 44 |
| signs, train + validation | 14 negative, 4 positive, rest neutral | same |

- 1,568 kept events are common to both. **66 are new**: Pouyanne 44 (36 in train + validation), Armstrong 19, plus 3 others. **11 left**: 4 of Pinault, now excluded by the Kering earnings windows, and 7 that are no longer shocks (their reference window changed when 0 views became missing).
- Exclusions: earnings 344, short history 167, company dominant 117, extreme market 40, missing returns 10, split gap 8.
- Still no tone: H2, and S- / S+ in H5, need signed events (QR3).

## Q8 placebos (fixed generator of #87; every draw in train + validation)

Mean CAR[0,2] is not different from zero for any placebo or sign. The one exception is time reversal on neutral events, p_t = 0.047 (n = 1,247, mean +0.18 %), read as noise among 13 tests. The real events are not different from zero either (neutral +0.05 %, p = 0.65): with no tone there is no sign to average along, so the effect is looked for in magnitude (SCAR).

## Q9 robustness

Spearman correlation of the person ranking with the reference (61 persons):
- **mean |CAR|:** 0.87 to 0.99 across variants (lowest: without the earnings filter, 0.87).
- **mean |SCAR|:**
  - z_wiki 2.5 / 4: 0.82 / 0.72;
  - windows [0,1] / [0,5] / [-1,1]: 0.85 / 0.76 / 0.65;
  - FF3: 0.87;
  - earnings 0 / 2: 0.68 / 0.96;
  - **without the earnings filter: 0.48, which upsets the ranking**, as on the old sample (0.49).
- The market-adjusted variant has no sigma, so it gets no SCAR score.
- The news-confirmed sample still has 15 kept events.

## SCAR robustness (`python -m kpr.validation.scar_robustness`, 43 companies)

| placebo | window | real | placebo | gap [95 % CI, company bootstrap] | Wilcoxon p two-sided (one-sided) | pooled gap [CI] |
|---|---|---|---|---|---|---|
| random dates | [0,1] | 0.857 | 0.741 | 0.116 [0.025, 0.216] | 0.092 (0.046) | 0.063 [-0.014, 0.149] |
| random dates | **[0,2]** | **0.845** | **0.736** | **0.109 [0.026, 0.197]** | **0.031 (0.016)** | 0.049 [-0.022, 0.120] |
| random dates | [0,5] | 0.839 | 0.712 | 0.127 [0.061, 0.197] | 0.001 (0.0005) | 0.074 [0.014, 0.140] |
| celebrities | [0,2] | 0.845 | 0.753 | 0.092 [0.003, 0.186] | 0.102 (0.051) | 0.050 [-0.032, 0.135] |
| wrong company | [0,2] | 0.845 | 0.702 | 0.143 [0.058, 0.230] | 0.005 (0.003) | 0.108 [0.031, 0.190] |

## Reading

- The direction is unchanged, and the company-bootstrap CI of the per-company gap stays above zero for random dates at all three windows. It is weaker than on the 2026-11-29 sample, though.
  - Against random dates at [0,2], the Wilcoxon p goes from 0.003 to 0.03.
  - The pooled gap (all events together) is no longer distinguishable from zero at [0,1] and [0,2].
  - Against unrelated celebrities, the gap is borderline (CI lower bound 0.003, p = 0.10).
  - Against the wrong-company placebo, it remains clear.
- Two reasons for caution:
  - The placebo side is one random draw. Over 20 seeds, the random-date placebo mean ranged from 0.65 to 0.74 (decisions/quant/2026-12-08-scar-robustness.md), so the p-value moves with the draw.
  - The new events (Pouyanne, Armstrong) enter with a placebo of their own. They are not a reweighting of the old sample.
- **For the app and the report:** the headline becomes this sample's figure, 0.85 vs 0.74 (gap 0.11, CI 0.03-0.20, p = 0.03): an association, weaker than first thought, and not causation.
- These numbers are rerun once more after data's earnings rebuild (#98 restores Kering in the manual CSV; the table is not rebuilt yet) and with the tone panel (QR3).

Why: data notes 2026-12-08-data-panel-rebuild.md and 2026-12-08-data-kering-earnings.md; planning request of 2026-12-08; dossier §7, §11.3, §11.4.
