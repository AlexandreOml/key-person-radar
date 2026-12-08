# Status: ml
Updated: 2026-12-08 20:05
Current: block of 2026-12-08 done; PRs #90 (deploy doc), #92 (Home headline) and this status PR
  wait for review
Done: M1-M11, M13, MR1 (#57, #64, #67), MR2 (#68), app texts (#70), high-V check (#71),
  V + volatility benchmark (#77), app redesign (#79), test years hidden in the app (#80),
  clean names + carousel in surname order (#85), Leader grid page (#89) merged; Streamlit Cloud
  deploy doc (PR #90 open: docs/deploy.md, Streamlit floor 1.67, checked on a clean install with
  Streamlit 1.68 and Plotly 7.2); Home "What we found" with quant's corrected result read from
  scar_robustness.csv via meta.json (PR #92 open: 0.84 vs 0.72, gap 0.13 [0.04, 0.21], p 0.003)
Blocked: S-/S+ need a tone source (0 tone_rel; 18 FinBERT-signed events in train + validation)
Needs from others: user, deploy the app on Streamlit Community Cloud by hand (steps in
  docs/deploy.md, after #90) and send the URL for the README "Live app" line (M13)
Next: README "Live app" URL once deployed; rerun export_app --association-only after quant's
  H2/H5 rerun on the #83 panel; MR3 once a tone source exists. M12 (final test evaluation) only
  with the user's written go
