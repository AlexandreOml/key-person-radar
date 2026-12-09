# 2. From attention to events, and how the data was split

> Owner: quant session (task Q13). Every number comes from `numbers/quant.json`, written by
> `scripts/quant_final_numbers.py` from the real tables. Nothing here is typed by hand.

**In one sentence:** out of {{n_shocks_raw}} attention spikes detected, {{n_events_usable}}
were clean enough to measure a stock reaction. The models learned on 2015–2021 and were
tuned on 2022–2023. The test period ({{test_period}}) stays closed until the single final
run: {{test_opened_on}}.

## 2.1 What counts as a shock

A shock is a day when attention on a person jumps far above its recent level (dossier §7.1–7.2):

- Wikipedia views more than {{param_z_wiki_min}} standard deviations above the previous
  {{param_attention_window_days}} days, with a {{param_attention_gap_days}}-day gap so that a
  spike does not inflate its own baseline;
- consecutive spike days within {{param_cluster_days}} days count as one event.

**Attention-only sample.** The dossier also asks for press confirmation (an article-count
spike on the same day). Our news source covers too few days before 2024, so only a handful
of shocks would have survived. The main sample therefore uses attention alone (team decision
of 2026-11-29). News is kept as a feature, and the press-confirmed rule is a robustness
variant.

**Sign of the shock.** The sign comes from the tone of the day's articles relative to the
person's usual coverage: below −{{param_tone_threshold}} standard deviation it is negative,
above +{{param_tone_threshold}} it is positive. No tone source was available for the study
period, so almost every shock is **neutral**:
- negative: {{n_neg}} usable events (train + validation);
- positive: {{n_pos}};
- neutral: {{n_neu}}.

This is the main limit of the project, and it is why S− and S+ cannot be estimated (§2.7).

## 2.2 The filtering funnel

Each step removes shocks where we could not tell whether the person, rather than something
else, moved the stock (dossier §7.4). A shock that fails several filters is counted at the
first one it fails, so the "Removed" column adds up to the total.

| Step | Rule | Shocks left | Removed | Why it matters |
| --- | --- | --- | --- | --- |
| 0. Detected | Rule of §2.1 | {{n_shocks_raw}} | | |
| 1. Earnings | Not within ±{{param_earnings_window}} session of a quarterly release | {{n_after_earnings}} | {{n_removed_earnings}} | Otherwise we would measure the results, not the person |
| 2. Company-driven news | The company page's attention spike is not {{param_company_dominance_z_gap}} standard deviations larger than the person's | {{n_after_company}} | {{n_removed_company}} | A product recall or an accident where the CEO is only quoted |
| 3. Extreme market days | Market move under {{param_extreme_market}} in absolute value | {{n_after_market}} | {{n_removed_market}} | The market model is unreliable on crash days |
| 4. Enough history | At least {{param_min_estimation_obs}} sessions to estimate beta | {{n_after_history}} | {{n_removed_history}} | Right after an IPO, beta is unknown |
| 5. Prices available | No missing return in the reaction window | {{n_after_returns}} | {{n_removed_returns}} | A CAR with a hole is not a CAR |
| 6. Split boundary | Not in the {{param_gap_sessions}} sessions before validation or test starts | {{n_events_usable}} | {{n_removed_gap}} | The reaction window would cross into the next period |

**The filter that flags the most shocks on its own is {{largest_filter}}**
({{n_flagged_earnings}} shocks). It became stricter at the end of the project. Kering's
results dates were added, then those of Renault, Unilever, Stellantis and Nestlé. As a
result, two shocks kept in an earlier run (Carlos Ghosn and Laurent Freixe) now fall on a
results day and are excluded.

**Did filtering change the mix?** Hardly:
- before the filters: {{share_neg_raw}} negative, {{share_pos_raw}} positive (shares of all shocks);
- after: {{share_neg_usable}} and {{share_pos_usable}}.

| Usable events | Negative | Neutral | Positive | Total |
| --- | --- | --- | --- | --- |
| Media-exposed group | {{n_media_neg}} | {{n_media_neu}} | {{n_media_pos}} | {{n_media}} |
| Control group | {{n_control_neg}} | {{n_control_neu}} | {{n_control_pos}} | {{n_control}} |

(Usable events outside the reserved natural experiments, all periods. These are counts, not results.)

## 2.3 Measuring the reaction

The abnormal return is the stock's return minus what the market explains. Beta comes from a
market model estimated over sessions {{param_estimation_window}} relative to the shock, on
the company's own market index (S&P 500 for US companies, STOXX Europe 600 for European
ones). The target is the cumulative abnormal return over sessions {{param_car_window}}
(CAR[0,2]). To compare people whose stocks are more or less volatile, the CAR is also
**standardised** (SCAR): it is divided by the stock's usual daily volatility times the square
root of the window length. When nothing happens, a SCAR has a spread of about one, whatever
the stock.

**First result, before any machine learning** (dossier §7.6, train + validation only):

| Group | Mean CAR[0,2] | t-stat | p-value | Events |
| --- | --- | --- | --- | --- |
| Negative shocks | {{car_mean_neg}} | {{car_t_neg}} | {{car_p_neg}} | {{n_neg}} |
| Neutral shocks | {{car_mean_neu}} | {{car_t_neu}} | {{car_p_neu}} | {{n_neu}} |
| Positive shocks | {{car_mean_pos}} | {{car_t_pos}} | {{car_p_pos}} | {{n_pos}} |

No mean is different from zero. This is expected for neutral shocks, which can push the
price either way, so averages cancel. The signed groups are far too small to say anything.
The effect is therefore looked for in the **size** of the move (|SCAR|, §2.6), not in its
direction.

## 2.4 How the data was split

**Why not a random split?** A random split would let the model learn from 2024 events to
predict 2019 events. In finance that is looking into the future, and it gives scores that
collapse in real use. All splits follow time (dossier §9.5).

| Set | Period | Usable events | Used for |
| --- | --- | --- | --- |
| Train | 2015–2021 | {{n_train}} | Fitting models and tuning hyperparameters by time-series cross-validation |
| Validation | 2022–2023 | {{n_validation}} | Choosing the final model, calibrating λ for the value share V |
| Test | {{test_period}} | {{n_test}} | Final evaluation, run **once**. Status: {{test_opened_on}} |
| Reserved | Natural experiments, any year | {{n_reserved}} | Validating the scores only, never seen in training |

**Safeguards against leakage:**

- a gap of {{param_gap_sessions}} sessions at each boundary, so that no reaction window
  straddles two periods;
- yearly attention ratios use the **previous** year only;
- scaling and feature selection are fitted inside each training fold;
- natural experiments and their neighbouring days are removed from all training data;
- placebo days are drawn in train and validation only, never in the test period;
- **the test period is closed** until the user's written go: no test-period return, score or
  error is reported anywhere in this page ({{test_opened_on}}).

**Cross-validation folds inside 2015–2021** (expanding window; usable events before the
inner gap of the ml harness):

| Fold | Train years | Validation year | Train events | Validation events |
| --- | --- | --- | --- | --- |
| 1 | {{cv_fold1_train_years}} | {{cv_fold1_val_year}} | {{n_cv_fold1_train}} | {{n_cv_fold1_val}} |
| 2 | {{cv_fold2_train_years}} | {{cv_fold2_val_year}} | {{n_cv_fold2_train}} | {{n_cv_fold2_val}} |
| 3 | {{cv_fold3_train_years}} | {{cv_fold3_val_year}} | {{n_cv_fold3_train}} | {{n_cv_fold3_val}} |
| 4 | {{cv_fold4_train_years}} | {{cv_fold4_val_year}} | {{n_cv_fold4_train}} | {{n_cv_fold4_val}} |

**Are the sets comparable?** The table describes the events, not their outcomes:

| | Train | Validation | Test |
| --- | --- | --- | --- |
| Share negative shocks | {{share_neg_train}} | {{share_neg_val}} | {{share_neg_test}} |
| Share US companies | {{share_us_train}} | {{share_us_val}} | {{share_us_test}} |
| Mean VIX on event days | {{vix_train}} | {{vix_val}} | {{vix_test}} |

Validation has the highest VIX (the 2022 rate shock) and the most signed shocks. The test
period has no signed shock at all, because no tone was available for 2024–2025.

## 2.5 Natural experiments kept aside

{{n_natural_candidates}} abrupt, documented changes of leader are listed: deaths, health
events, arrests, dismissals and surprise appointments ({{n_natural_outside_universe}} of
them at companies outside the universe). They are never used to train a model. Some serve
to calibrate λ (training period only); the others validate the scores.

The table comes from `natural_experiments` in `numbers/quant.json` (person, company, date,
kind, wanted by the company or not, real CAR[0,2] and CAR[0,5]):
- {{n_natural_with_car}} candidates have a real CAR shown;
- {{n_natural_car_withheld}} candidates dated in the test period show **pending M12**, because their CAR is a test-period return.

Q10 compares each case's reaction with the person's ex ante value share V
(`decisions/quant/2026-12-09-h5-hypotheses.md`). With so few clean cases, it shows no
evidence either way.

## 2.6 Is the reaction real? Placebos and robustness

**Placebos** (dossier §11.3) are fake shocks where nothing should happen. We compare the mean
|SCAR| per company of the {{scar_n_real}} real shocks with each placebo, on the
pre-registered window [0,2]. The 95 % intervals come from a bootstrap that draws companies,
not events, because the events of one company are not independent.

| Placebo | Real | Placebo | Gap [95 % interval] | p-value |
| --- | --- | --- | --- | --- |
| Random calm dates of the same person | {{scar_rd_02_real}} | {{scar_rd_02_placebo}} | {{scar_rd_02_gap}} [{{scar_rd_02_gap_lo}}, {{scar_rd_02_gap_hi}}] | {{scar_rd_02_p}} |
| Same shock put on a company of another sector | {{scar_wc_02_real}} | {{scar_wc_02_placebo}} | {{scar_wc_02_gap}} [{{scar_wc_02_gap_lo}}, {{scar_wc_02_gap_hi}}] | {{scar_wc_02_p}} |
| Attention spikes of unrelated celebrities (athletes, actors) | {{scar_up_02_real}} | {{scar_up_02_placebo}} | {{scar_up_02_gap}} [{{scar_up_02_gap_lo}}, {{scar_up_02_gap_hi}}] | {{scar_up_02_p}} |

**How to read it:**
- On a key person's attention shock, the stock moves more than on a random calm day of the
  same person, and more than a company of another sector does on the same day.
- Against random dates the gap stays positive on the other windows: [0,1] gives
  {{scar_rd_01_gap}} [{{scar_rd_01_gap_lo}}, {{scar_rd_01_gap_hi}}], and [0,5] gives
  {{scar_rd_05_gap}} [{{scar_rd_05_gap_lo}}, {{scar_rd_05_gap_hi}}]. Against the wrong
  company, the [0,5] interval is [{{scar_wc_05_gap_lo}}, {{scar_wc_05_gap_hi}}].
- **Against unrelated celebrities, the gap is not distinguishable from zero on the [0,2]
  window** (p = {{scar_up_02_p}}). It is positive only on the shorter [0,1] window
  ({{scar_up_01_gap}} [{{scar_up_01_gap_lo}}, {{scar_up_01_gap_hi}}]), which is a secondary
  observation, not the headline. So part of the extra movement may come with any large
  Wikipedia spike, not only with a key person's.
- The placebo side is one random draw, and the p-value changes noticeably from one draw to
  another. Read the p-values as orders of magnitude.
- **Association, not causation.** An attention spike can carry company news. Real events
  pass the filters of §2.2 and placebos do not. The p-values are not corrected for the
  number of tests.

**Robustness of the person ranking** (dossier §11.4). We rank the {{q9_car_n_persons}}
persons by their mean |CAR|, then by their mean |SCAR|, and compare with the ranking under
each variant (Spearman rank correlation).

| Variant | Ranking by mean \|CAR\| | Ranking by mean \|SCAR\| |
| --- | --- | --- |
| Lower shock threshold (2.5) | {{q9_car_z_wiki_2_5}} | {{q9_scar_z_wiki_2_5}} |
| Higher shock threshold (4) | {{q9_car_z_wiki_4}} | {{q9_scar_z_wiki_4}} |
| Window [0,1] | {{q9_car_window_0_1}} | {{q9_scar_window_0_1}} |
| Window [0,5] | {{q9_car_window_0_5}} | {{q9_scar_window_0_5}} |
| Window [−1,1] | {{q9_car_window_m1_1}} | {{q9_scar_window_m1_1}} |
| Fama-French 3 factors | {{q9_car_ff3}} | {{q9_scar_ff3}} |
| Earnings window 0 / 2 sessions | {{q9_car_earnings_0}} / {{q9_car_earnings_2}} | {{q9_scar_earnings_0}} / {{q9_scar_earnings_2}} |
| No earnings filter | {{q9_car_earnings_none}} | {{q9_scar_earnings_none}} |

The ranking by |CAR| barely moves, because much of it reflects how volatile each stock is.
The ranking by |SCAR| removes volatility and is less stable. It is upset when the earnings
filter is dropped, which shows how much results days would otherwise dominate.

## 2.7 Hypotheses H2 and H5 (dossier §11.5)

- **H2, bad news weighs more than good news: not estimable.** It needs S− and S+ for each
  person, and these need signed shocks. There are {{n_neg}} negative and {{n_pos}} positive
  usable events, and {{h2_n}} persons have both scores. The method is ready; the tone input
  is missing.
- **H5, Jensen Huang against Patrick Pouyanné:** in {{h5_year}}, V is {{h5_huang_v}} %
  [{{h5_huang_v_lo}}, {{h5_huang_v_hi}}] for Huang and {{h5_pouyanne_v}} %
  [{{h5_pouyanne_v_lo}}, {{h5_pouyanne_v_hi}}] for Pouyanné. Verdict: {{h5_verdict}}. Huang's
  estimate is higher in every year, but the intervals overlap every year, and V follows each
  stock's volatility closely. For S− and S+: {{h5_s_verdict}}.

## 2.8 Out of sample: Nvidia, November 2026 (dossier §11.6)

This is one case. It illustrates the method and proves nothing statistically. The dates come
from a hand-sourced file, and the stock is compared with {{case_index}} (the equal-weight S&P
500, in which Nvidia weighs very little). All figures are in %, log returns.

| Event | J0 | CAR[0,2] | CAR[0,5] | Raw return [0,2] | CAR[0,2] against the S&P 500 |
| --- | --- | --- | --- | --- | --- |
| Resignation | {{case_resign_j0}} | {{case_resign_car_0_2_pct}} | {{case_resign_car_0_5_pct}} | {{case_resign_raw_0_2_pct}} | {{case_resign_gspc_car_0_2_pct}} |
| Reinstatement | {{case_reinstate_j0}} | {{case_reinstate_car_0_2_pct}} | {{case_reinstate_car_0_5_pct}} | {{case_reinstate_raw_0_2_pct}} | {{case_reinstate_gspc_car_0_2_pct}} |
| Memo and board probe (approximate date) | {{case_memo_j0}} | {{case_memo_car_0_2_pct}} | {{case_memo_car_0_5_pct}} | {{case_memo_raw_0_2_pct}} | {{case_memo_gspc_car_0_2_pct}} |

**Huang's absence and the control:**
- **While Huang was away** ({{case_absence_start}} to {{case_absence_end}}), the abnormal
  return adds up to {{case_absence_car_pct}} (raw {{case_absence_raw_pct}}).
- **The control:** record quarterly results presented without him on
  {{case_control_day}} moved the stock by {{case_control_ar0_pct}} then
  {{case_control_ar1_pct}} ({{case_control_car_pct}} over the two days).

**Limits:**
- A New York Times report shares the resignation's reaction day, so the two cannot be told
  apart.
- The memo's [0,5] window contains the resignation itself.
- The stock was already falling before the scandal.
- Model verdict: {{case_verdict}}.

## Numbers to produce (`scripts/quant_final_numbers.py` → `numbers/quant.json`)

| Placeholder | Meaning | Source |
| --- | --- | --- |
| `param_*` | Thresholds actually used | `config/params/quant.yaml` |
| `n_shocks_raw`, `n_after_*`, `n_removed_*`, `n_flagged_*`, `largest_filter`, `n_events_usable` | Filtering funnel | `events`, columns `excluded` and `exclusion_reason` |
| `share_*_raw`, `share_*_usable` | Sign mix before and after filtering | `events.sign` |
| `n_media_*`, `n_control_*` | Usable events by group and sign | `events` joined with `config/universe.yaml` |
| `car_mean_*`, `car_t_*`, `car_p_*`, `n_neg`, `n_neu`, `n_pos` | Event study, train + validation | `events` where `excluded` is false and `split` is train or validation |
| `n_train`, `n_validation`, `n_test`, `n_reserved` | Split sizes (usable events) | `events.split` |
| `cv_fold*`, `n_cv_fold*` | Expanding-window folds | usable train events by J0 year |
| `share_neg_*`, `share_us_*`, `vix_*` | Comparability of the sets | `events` joined with `universe.yaml` and `vix` |
| `test_period`, `test_opened_on` | Test years; date of the single test run, "pending M12" until then | `quant.yaml`; `decisions/ml/` entry for task M12 |
| `n_natural_*`, `natural_experiments` | Natural experiments, CAR withheld in the test period | `config/natural_experiments.csv`, market model |
| `scar_<rd\|wc\|up>_<01\|02\|05>_*`, `scar_n_real` | Real vs placebo mean \|SCAR\| per company | `processed/validation/scar_robustness.csv` |
| `q9_car_*`, `q9_scar_*` | Rank stability across variants | `processed/validation/robustness.csv`, `robustness_scar/robustness.csv` |
| `h2_n`, `h5_*` | Hypotheses H2 and H5 | `processed/validation/hypotheses_h2.csv`, `hypotheses_h5.csv` |
| `case_*` | Nvidia 2026 case | `processed/validation/case_nvidia.json` |
