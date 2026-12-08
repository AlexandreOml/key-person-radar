# Status: ml
Updated: 2026-12-09 00:25
Current: final scores and app export on quant's last events, PR ml/scores-final, waiting for
  review
Done: M1-M11, M13, MR1 (#57, #64, #67), MR2 (#68), app texts (#70), high-V check (#71),
  V + volatility benchmark (#77), app redesign (#79), test years hidden in the app (#80),
  clean names + carousel in surname order (#85), Leader grid page (#89), Streamlit Cloud deploy
  doc (#90), Home "What we found" from scar_robustness.csv (#92), Nvidia 2026 case page (#107)
  merged. Final run 2026-12-09 on quant's events of 00:00 (panel of #108): features rebuilt
  (2271 events x 64; the 11-30 table missed 47 kept events), sensitivity, value, smoothing ->
  scores.parquet 00:09 (405 person-years, 64 persons, 43 companies, V median 5.98 %, lambda
  2.95 on 2 departures, Spearman V-vol 0.709); full export_app: 1,284 shocks kept in the app
  (1,632 kept minus 347 test and 1 reserved event of 2024, hidden), headline 0.85 vs 0.73, gap
  0.12 [0.04, 0.20], p 0.005, 43 companies; case_study.json with quant's verdict text
Blocked: nothing. S-/S+ stay "not estimable" (user decision 2026-12-08: no full GDELT tone
  before the defense, tone = future work; MR3 dropped)
Needs from others: user, deploy the app on Streamlit Community Cloud by hand (docs/deploy.md)
  and send the URL for the README "Live app" line (M13)
Next: nothing scheduled. M12 (final test evaluation) only with the user's written go
