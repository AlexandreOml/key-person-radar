Date: 2026-11-29
Session: quant
Decision: attention-only shocks are the main sample (task QR1); the dossier's news-confirmed rule becomes the Q9 variant `news_confirmed`
- User decision of 2026-11-29 (PARALLEL_SESSIONS.md §12), contract #53 (z_news nullable in events). quant.yaml: `shocks.z_news_min: null`, `shocks.min_articles: null`; the rule z_news > 2 and at least 3 articles moves to `robustness.news_confirmed`, a variant of the robustness runner. Detection, clustering, filters and CARs are otherwise unchanged. News becomes a feature (z_news, n_articles), not a filter.
- Placebo calm days: a missing z_news (no measurable news spike, the usual case without articles) now counts as calm news; before, calm days needed |z_news| < 1, which left out most days of the real panel.
- Fixture tests that check the recovery of the planted events use the news-confirmed rule, the one the synthetic generator plants with; a new test checks that the attention-only default finds at least as many shocks and covers every news-confirmed one.
- Real events rewritten on 2026-11-29 (origin/main 762577d, real panel of 2026-11-29). Funnel of both samples (processed/validation/threshold_scan.csv; main sample also in quant_numbers_default.json), each shock counted at its first failed filter:

| sample | peak days | shocks | earnings | company | market | history | returns | gap | usable | train | val | test | reserved |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| attention-only (main) | 5267 | 2190 | 329 | 107 (127 flagged) | 36 (39) | 136 (155) | 6 (9) | 8 | 1568 | 926 | 305 | 332 | 5 |
| news-confirmed (variant) | 37 | 26 | 9 | 0 (1) | 0 | 2 | 0 | 0 | 15 | 12 | 3 | 0 | 0 |

  Main sample: 68 persons, 42 companies, US share 77 % in train, 85 % in validation, 83 % in test; 1440 media and 123 control events; z_news missing on 1276 of the 1568 usable events, 81 with at least one article, no tone (every sign neutral until QR2 / QR3).
- Q7 on kept train + validation (n = 1231): CAR[0,2] +0.04 % (p = 0.70); CAR[-5,-1] +0.20 % (p = 0.13). |CAR[0,2]| media 2.50 % vs control 1.34 % (Welch p = 4e-12), but most of that gap is volatility: on calm random dates the same companies give 2.10 % vs 1.09 % (time reversal 2.17 % vs 1.10 %). The shock-day excess over random dates is about +0.4 pt for media and +0.25 pt for control, roughly +20 % in both groups.
- Q8 (CAR[0,2] mean): random_dates +0.06 % (p = 0.49), wrong_company -0.18 % (p = 0.07), time_reversal +0.16 % (p = 0.07); real +0.04 % (p = 0.70). No placebo effect; with neutral signs only, the mean CAR is not expected to move, so the signed test waits for tone. unrelated_people still needs data's panel of unrelated celebrities.
- Q9 (`--score mean_abs_car`, 59 persons with 3 or more kept events): Spearman with the reference 0.87-0.99 for every variant (z_wiki 2.5: 0.93, 4: 0.93; windows 0.90-0.94; market-adjusted 0.98; FF3 0.96; earnings 0 / 2 / none: 0.93 / 0.99 / 0.87); none upsets the ranking. news_confirmed leaves 15 events and one person, so its correlation is undefined until GDELT fills the news (QR3). Caveat: mean |CAR| largely ranks stock volatility, so this stability says more about the pipeline than about key-person sensitivity; the real check comes with ml's scores (M10) and signed events.
- docs/final/02 still describes the news-confirmed rule ("confirmed by the press", {{param_z_news_min}}); quant rewrites it in week 4 (Q13) with both funnels.
Why: PARALLEL_SESSIONS.md §12 (QR1), contract #53, decisions/quant/2026-11-29-threshold-scan.md.
