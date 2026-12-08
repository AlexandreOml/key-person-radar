Date: 2026-12-09
Session: quant
Decision: the single final rerun before the freeze. Events, Q7, Q8 placebos, Q9 and the SCAR robustness run on the panel of data PR #108 (EU earnings dates). These are the outputs that the scores, the app and docs/final use. Headline: real shocks vs random dates, mean |SCAR[0,2]| per company **0.85 vs 0.73, gap 0.12, 95 % company-bootstrap CI [0.04, 0.20], two-sided Wilcoxon p = 0.005**. It is an association, not causation, and it does not hold against the unrelated-celebrities placebo at [0,2].

## What changed since #101

- Panel of #108: only `earnings_window` changed, with 162 more sessions flagged (RNO 60, ULVR 48, STLAM 39, NESN 15). Views, z, returns and vix are identical. There is still no tone (user decision of 2026-12-08: no QR3 before the defence).
- Events: 2,271 shocks, **1,632 kept**:

| | 2026-11-29 events | #101 | final (#108) |
|---|---|---|---|
| kept | 1,579 | 1,634 | 1,632 |
| train / validation / test / reserved | 931 / 309 / 334 / 5 | 957 / 325 / 348 / 4 | 956 / 325 / 347 / 4 |
| signs, train + validation | 14 neg., 4 pos. | same | same |

- Two kept events of #101 move to "excluded: earnings": carlos_ghosn-20180216 (train) and laurent_freixe-20250213 (test). Earnings exclusions go from 344 to 347.

## Results (train + validation only)

- **Q8 placebos:** no mean CAR different from zero. Time reversal on neutral events is p_t = 0.048 (n = 1,246), read as noise among 13 tests. The real events show no mean either, because without tone there is no sign to average along.
- **Q9 (61 persons):**
  - Mean |CAR| ranking: Spearman 0.87 to 0.99 with the reference across variants.
  - Mean |SCAR| ranking: 0.65 to 0.96, and **0.48 without the earnings filter, which upsets the ranking**.
  - These are the same as in #101 to the second decimal.
- **SCAR robustness** (`python -m kpr.validation.scar_robustness`, 43 companies):

| placebo | window | real | placebo | gap [95 % CI, company bootstrap] | Wilcoxon p two-sided | pooled gap [CI] |
|---|---|---|---|---|---|---|
| random dates | [0,1] | 0.857 | 0.724 | 0.133 [0.044, 0.228] | 0.023 | 0.085 [0.009, 0.170] |
| random dates | **[0,2]** | **0.846** | **0.728** | **0.118 [0.043, 0.200]** | **0.005** | 0.067 [0.000, 0.137] |
| random dates | [0,5] | 0.839 | 0.724 | 0.116 [0.041, 0.192] | 0.005 | 0.075 [0.011, 0.143] |
| celebrities | [0,1] | 0.857 | 0.716 | 0.140 [0.034, 0.247] | 0.022 | 0.114 [0.009, 0.216] |
| celebrities | [0,2] | 0.846 | 0.775 | 0.071 [-0.040, 0.180] | 0.128 | 0.048 [-0.055, 0.149] |
| celebrities | [0,5] | 0.839 | 0.800 | 0.039 [-0.054, 0.131] | 0.214 | 0.033 [-0.056, 0.121] |
| wrong company | [0,1] | 0.857 | 0.694 | 0.162 [0.080, 0.248] | 0.001 | 0.124 [0.049, 0.203] |
| wrong company | [0,2] | 0.846 | 0.714 | 0.132 [0.057, 0.211] | 0.007 | 0.106 [0.041, 0.178] |
| wrong company | [0,5] | 0.839 | 0.774 | 0.065 [0.009, 0.125] | 0.102 | 0.048 [-0.013, 0.115] |

## Reading, for the app and docs/final

- **Headline (app):** 0.85 vs 0.73, gap 0.12, CI 0.04-0.20, two-sided p = 0.005 (random dates, [0,2]).
- **History of this figure:**
  - published 0.84 vs 0.74 (p = 0.006, one-sided);
  - after the placebo fix, 0.84 vs 0.72 (p = 0.003);
  - #101, 0.85 vs 0.74 (p = 0.03);
  - final, 0.85 vs 0.73 (p = 0.005).
- **Why the p-value moves:**
  - The gap stays between 0.11 and 0.13 throughout, while the p-value moves with the single placebo draw. A new event set gives a new draw.
  - Over 20 seeds the random-date placebo mean ranged from 0.65 to 0.74 (decisions/quant/2026-12-08-scar-robustness.md). The p-value is therefore read as "around 0.005-0.03", not as a precise number.
- **Against the other placebos:**
  - Against random dates and the wrong company, the gap holds at every window.
  - **Against unrelated celebrities, it holds only at [0,1]**; at [0,2] and [0,5] the CI includes zero.
  - So part of the excess may be what any big Wikipedia spike comes with, not something specific to a key person.
- Association, not causation: the shocks are attention-only and can carry company news, real events are filtered while placebos are not, and the p-values are nominal.
- H2, and S- / S+ in H5, are not estimable: 14 negative and 4 positive events in train + validation, and no tone source.

## Also written

`processed/validation/case_nvidia.json` and `.md` (Q12, `--crisis-runs` on data's #94 files; ml's #107 accepts a missing expected CAR). Same figures as in decisions/quant/2026-12-08-case-nvidia-2026.md. The verdict waits for the M12 go.

Why: planning request of 2026-12-09 (single final rerun after #108); dossier §7, §11.3, §11.4, §11.6.
