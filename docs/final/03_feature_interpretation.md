# 3. What each variable tells us, and how to read the scores

> Owner: ml session (task M14). Every number below comes from `numbers/ml.json`, written by
> `scripts/ml_final_numbers.py` from the final tables. Training and validation years only:
> nothing here uses the test years (2024–2025), which stay closed until the final test run.

**In one sentence:** {{headline_finding}}. The CEO's age and tenure {{age_tenure_finding}}.

## 3.1 How to read this page

- **Association, not causation.** "Bigger companies come with smaller reactions" means that,
  in our data and other things equal, the two go together. It does not mean that size causes
  the smaller reaction.
- **What is modelled.** The final model predicts the **size** of the stock's abnormal return
  over the three sessions after an attention shock (|CAR| from J0 to J+2), not its
  direction. It is the model behind V: a Lasso (penalty {{param_lasso_alpha}}) fitted on the
  {{n_train_events}} training shocks, with {{n_final_features}} variables. Two candidate
  variables are left out of it: {{excluded_features}}.
- **Other things equal.** Each effect is read with the other variables held fixed.
- **Three ways to see an effect,** and an effect is only claimed when they agree:
  1. sign and size of the Lasso coefficient, in points of |CAR| per standard deviation of
     the variable ("dropped (0)": the Lasso set it to zero);
  2. SHAP reading of a gradient-boosted tree model of the same target, on the
     {{n_validation_events}} validation shocks: the variable's share of the total mean
     |SHAP|, and whether higher values go with larger or smaller moves;
  3. stability: share of {{param_stability_bootstrap}} bootstrap Lasso fits that keep the
     variable (reliable at {{param_stability_threshold}} or more).
- **How good is the model?** On the validation shocks its mean absolute error is
  {{mae_final}} points of |CAR|, against {{mae_b0}} for the simplest benchmark (each
  company's average reaction). The gain is small: most of the size of a reaction is not
  predictable from these variables.
- **Tone is absent.** {{n_tone_events}} of the modelled shocks have a press tone, and only
  {{n_signed_events}} have a sign (bad or good news), far below the
  {{param_min_signed_events}} a three-year window needs. The tone variables
  ({{n_no_data_features}}: {{no_data_features}}) are therefore empty, and **S− and S+ (the
  reaction to bad and to good news) are not estimable**. Measuring tone is future work.

## 3.2 Variable dictionary

Every variable of the final model has one line ("Known at J0" is yes for all of them: no
information from the future). "No data" means the column is empty in our sample.

| Variable | Family | Definition | Source | Expected effect (hypothesis) | Lasso | SHAP | Stability |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `z_wiki` | A. Shock intensity | Wikipedia views vs the previous 60 days, in standard deviations | `panel` | Bigger spike, bigger reaction | {{coef_z_wiki}} | {{shap_z_wiki}} | {{stab_z_wiki}} |
| `z_news` | A | Article count vs normal, in standard deviations | `panel` | Same | {{coef_z_news}} | {{shap_z_news}} | {{stab_z_news}} |
| `log_views` | A | Log of the Wikipedia views on the shock day | `wiki_views` | Same | {{coef_log_views}} | {{shap_log_views}} | {{stab_log_views}} |
| `log_articles` | A | Log of the article count on the shock day | `panel` | Same | {{coef_log_articles}} | {{shap_log_articles}} | {{stab_log_articles}} |
| `peak_days` | A | Days the spike stays above 2 standard deviations | `panel` | Longer burst, bigger reaction | {{coef_peak_days}} | {{shap_peak_days}} | {{stab_peak_days}} |
| `local_en_ratio` | A | Local-language over English Wikipedia views | `wiki_views` | Local news story vs global one | {{coef_local_en_ratio}} | {{shap_local_en_ratio}} | {{stab_local_en_ratio}} |
| `tone_rel` | B. Tone | Press tone of the day minus the person's usual tone | `events` | Negative tone, negative reaction | {{coef_tone_rel}} | {{shap_tone_rel}} | {{stab_tone_rel}} |
| `tone_neg_share` | B | Share of negative articles | `events` | Same | {{coef_tone_neg_share}} | {{shap_tone_neg_share}} | {{stab_tone_neg_share}} |
| `tone_std` | B | Dispersion of the tone across articles | `panel` | Mixed coverage, smaller reaction | {{coef_tone_std}} | {{shap_tone_std}} | {{stab_tone_std}} |
| `tone_neg` | B | Negative part of the relative tone | `events` | Larger reaction to bad news | {{coef_tone_neg}} | {{shap_tone_neg}} | {{stab_tone_neg}} |
| `tone_pos` | B | Positive part of the relative tone | `events` | Smaller than `tone_neg` (asymmetry, H2) | {{coef_tone_pos}} | {{shap_tone_pos}} | {{stab_tone_pos}} |
| `tone_x_attention` | Interaction | Tone times attention share | `events`, `trends_ratio` | Tone matters more for a dominant person | {{coef_tone_x_attention}} | {{shap_tone_x_attention}} | {{stab_tone_x_attention}} |
| `tone_x_founder` | Interaction | Tone times founder | `events`, `mandates` | Tone matters more for a founder | {{coef_tone_x_founder}} | {{shap_tone_x_founder}} | {{stab_tone_x_founder}} |
| `founder` | C. Person | Founder still in office | `mandates.founder` | Larger reactions (H3) | {{coef_founder}} | {{shap_founder}} | {{stab_founder}} |
| `ceo_age` | C | Age in years on J0 | `mandates.birth_date` | See §3.3 | {{coef_ceo_age}} | {{shap_ceo_age}} | {{stab_ceo_age}} |
| `tenure_years` | C | Years in the role on J0 | `mandates.start` | See §3.4 | {{coef_tenure_years}} | {{shap_tenure_years}} | {{stab_tenure_years}} |
| `attention_share` | C | Google Trends ratio person / company, previous year | `trends_ratio` | Larger when the person dominates the brand | {{coef_attention_share}} | {{shap_attention_share}} | {{stab_attention_share}} |
| `views_ratio` | C | Person / company Wikipedia views, previous year | `wiki_views` | Same | {{coef_views_ratio}} | {{shap_views_ratio}} | {{stab_views_ratio}} |
| `role_CEO` | C | Role is CEO (one-hot) | `mandates.role` | CEO above other roles | {{coef_role_CEO}} | {{shap_role_CEO}} | {{stab_role_CEO}} |
| `role_CFO` | C | Role is CFO | `mandates.role` | Below CEO | {{coef_role_CFO}} | {{shap_role_CFO}} | {{stab_role_CFO}} |
| `role_chair` | C | Role is chair | `mandates.role` | Below CEO | {{coef_role_chair}} | {{shap_role_chair}} | {{stab_role_chair}} |
| `role_founder` | C | Role recorded as founder | `mandates.role` | Above other roles | {{coef_role_founder}} | {{shap_role_founder}} | {{stab_role_founder}} |
| `role_other` | C | Any other role | `mandates.role` | Below CEO | {{coef_role_other}} | {{shap_role_other}} | {{stab_role_other}} |
| `z_company` | D. Specificity | Company Wikipedia z-score on the same day | `panel` | Company-wide news, larger reaction | {{coef_z_company}} | {{shap_z_company}} | {{stab_z_company}} |
| `specificity` | D | Person z-score minus company z-score | `panel` | Larger when the news is really about the person | {{coef_specificity}} | {{shap_specificity}} | {{stab_specificity}} |
| `log_mcap` | E. Context | Log market capitalisation | `prices` | Smaller reactions for giants | {{coef_log_mcap}} | {{shap_log_mcap}} | {{stab_log_mcap}} |
| `vol_20d` | E | Stock volatility over the 20 sessions before | `prices` | Larger reactions when already volatile | {{coef_vol_20d}} | {{shap_vol_20d}} | {{stab_vol_20d}} |
| `vix` | E | Market fear index on J0 | `vix` | Larger reactions in stressed markets | {{coef_vix}} | {{shap_vix}} | {{stab_vix}} |
| `mkt_ret_j0` | E | Market return on J0 | `market` | Large market days blur the reaction | {{coef_mkt_ret_j0}} | {{shap_mkt_ret_j0}} | {{stab_mkt_ret_j0}} |
| `car_m5_m1` | E | Abnormal return over the 5 sessions before | `events` | Checks for news leaking before the spike | {{coef_car_m5_m1}} | {{shap_car_m5_m1}} | {{stab_car_m5_m1}} |
| `region_US` | E | Company listed in the US | `universe` | Region effects | {{coef_region_US}} | {{shap_region_US}} | {{stab_region_US}} |
| `region_EU` | E | Company listed in Europe | `universe` | Same | {{coef_region_EU}} | {{shap_region_EU}} | {{stab_region_EU}} |
| `region_other` | E | Any other listing | `universe` | Same | {{coef_region_other}} | {{shap_region_other}} | {{stab_region_other}} |

The {{n_sector_dummies}} sector dummies (family E, source `universe`, one per sector, a
control for sector-wide reaction sizes):

{{sector_table}}

**Reading.** The Lasso keeps {{n_lasso_nonzero}} variables; the largest are {{lasso_top}}.
On the SHAP side, the market context (family E) carries {{shap_family_E_market}} of the
total, the person (family C) {{shap_family_C_person}}, the shock intensity (family A)
{{shap_family_A_intensity}} and the specificity (family D) {{shap_family_D_specificity}}.
**Limit:** a variable can carry SHAP weight in the tree model and still be dropped by the
Lasso or be unstable across bootstrap fits; only agreement of the three is read as a
finding.

## 3.3 Focus: the CEO's age

**Why it could matter:** an older CEO may raise succession questions faster; a young CEO
may carry more of the company's story. The two stories predict opposite signs.

**Pitfalls:** age and tenure move together (correlation {{corr_age_tenure}} on the
training shocks); founders are often older; {{n_missing_birth_date}} of the
{{n_persons}} people have no known birth date, and missing ages ({{missing_ceo_age}} of
the training shocks) are filled with the training median inside the model.

**Result:** Lasso {{coef_ceo_age}}, SHAP {{shap_ceo_age}}, stability {{stab_ceo_age}}. **{{age_finding}}.** **Limit:** a weak or unstable effect in 64 people is not proof that age
does not matter, only that our data cannot show it.

## 3.4 Focus: tenure in the company

**Why it could matter:** a long tenure can make the person and the company one in the
market's eyes, or prove that the company runs well around them.

**Pitfalls:** survivorship (long-tenure CEOs are the ones who were not replaced, a
selected, successful group) and succession resets (tenure falls to zero at a change of
CEO).

**Result:** Lasso {{coef_tenure_years}}, SHAP {{shap_tenure_years}}, stability
{{stab_tenure_years}}: **{{tenure_finding}}.** **Limit:** survivorship
alone could hide an effect, in either direction.

## 3.5 Founders, media figures and the bad-news asymmetry

- **Founders and media figures (H3).** Before any control, V is higher for founders
  ({{h3_founder_v1}} % vs {{h3_founder_v2}} % for the others, {{h3_founder_n1}} vs
  {{h3_founder_n2}} people, Mann-Whitney p = {{h3_founder_p_raw}}) and for media figures
  ({{h3_media_v1}} % vs {{h3_media_v2}} % for the control group, {{h3_media_n1}} vs
  {{h3_media_n2}} people, p = {{h3_media_p_raw}}). Once the stock's volatility is added as
  a control, the gaps {{h3_finding}} (p = {{h3_founder_p_controlled}} for founders,
  {{h3_media_p_controlled}} for media figures). **Reading:** founders and media figures
  lead more volatile stocks; V does not show that they matter more as people. **Limit:**
  few people per group, and V itself follows volatility.
- **Attention share.** `attention_share` and `views_ratio` measure how much of the brand's
  attention the person takes: {{attention_finding}} (see §3.2).
- **Asymmetry (H2).** Not estimable: without tone, bad and good news cannot be separated,
  so the S−/S+ ratio does not exist in this version.

## 3.6 What feature selection kept

Selection suite of task M9 on the {{n_train_events}} training shocks, all candidate
variables (including the two left out of the final model). A selector "keeps" a variable
chosen in at least {{param_keep_fold_share}} of the time-series folds; empty tone columns
are left out of these lists.

| Method | Variables kept |
| --- | --- |
| Filter (mutual information or mRMR) | {{kept_filter}} |
| Wrapper (RFE with a random forest) | {{kept_wrapper}} |
| Embedded (Lasso) | {{kept_lasso}} |
| Stability (bootstrap Lasso, ≥ {{param_stability_threshold}}) | {{kept_stability}} |

**Reading:** {{selection_finding}}. **Limit:** selection is run on the training
years only, with a small sample per person.

## 3.7 How to read the scores in the app

- **V (% of market value, with interval):** a **stock-level estimate** of how much the stock
  would move on an extreme attention shock, scaled by {{v_departures}} real abrupt
  departures (factor {{v_lambda}}); median {{v_median}} % over {{n_person_years}}
  person-years. It follows the stock's volatility (Spearman {{spearman_v_volatility}}), so
  the app always shows it next to a volatility-only benchmark. It is not the value of a
  person, it never ranks people, and it is a model extrapolation, never a valuation.
- **S− and S+:** not estimable in this version (no tone). The app says so wherever they
  would appear.
- **Π (share of variance):** share of the stock's yearly variance that fell on the
  person's shock days. It needs no model, so it is a sanity check for V.
- **"Low confidence" badge:** fewer than 8 signed shocks for the person-year, which is every
  person-year today.

Ready-to-paste blurbs:

- *V:* "A stock-level estimate: how much this stock would move on an extreme attention
  shock about its leader. It mostly reflects the stock's volatility; compare it with the
  benchmark next to it. It does not rank people."
- *S−/S+:* "Not estimable yet: the reaction to bad and good news needs the tone of the
  press, which these shocks do not have."
- *Π:* "Share of the stock's own yearly ups and downs that happened around this person's
  attention spikes. A model-free check, not a cause."

## Numbers to produce (`scripts/ml_final_numbers.py` → `numbers/ml.json`)

| Placeholder | Meaning | Source |
| --- | --- | --- |
| `param_*` | Settings actually used | `config/params/ml.yaml` |
| `coef_*` | Lasso coefficient of the final \|CAR\| model, points per SD | Lasso of V refitted on train |
| `shap_*`, `shap_family_*` | Mean \|SHAP\| share and direction | Tuned HGB \|CAR\| model, validation shocks |
| `stab_*`, `kept_*` | Stability share; variables kept per selector | `processed/models/selection_car_abs.csv` |
| `sector_table` | Same three readings for each sector dummy | As above |
| `mae_final`, `mae_b0` | Validation MAE (points of \|CAR\|) | Final Lasso; company-mean benchmark |
| `n_tone_events`, `n_signed_events`, `no_data_features` | Tone coverage | `events`, `features` |
| `corr_age_tenure`, `n_missing_birth_date`, `missing_ceo_age` | Age diagnostics | `features`, `mandates` |
| `h3_*` | Founders / media vs others, raw and volatility-controlled | `processed/validation/benchmark_h3*.csv` |
| `v_*`, `spearman_v_volatility`, `n_person_years` | V summary | `scores`, `value.parquet`, `value_benchmark.parquet` |
| `placebo_*` | Headline against each placebo, window J0 to J+2 (Methodology page) | `processed/validation/scar_robustness.csv` |
| `*_finding` | One-line conclusions built by rule from the numbers | `final_numbers.py` |
