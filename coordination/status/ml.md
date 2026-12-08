# Status: ml
Updated: 2026-12-09 00:20
Current: Nvidia 2026 case page (timeline of the November crisis above the NVDA price) in its
  PR ml/case-nvidia-page, waiting for review
Done: M1-M11, M13, MR1 (#57, #64, #67), MR2 (#68), app texts (#70), high-V check (#71),
  V + volatility benchmark (#77), app redesign (#79), test years hidden in the app (#80),
  clean names + carousel in surname order (#85), Leader grid page (#89), Streamlit Cloud deploy
  doc (#90), Home "What we found" from scar_robustness.csv (#92, CI fix 4d511a6) merged.
  Case page: export builds app/data/case_study.json from config/case_nvidia_events.csv (roles
  crisis, control, competing_news) and data's interim/case_nvidia/ prices, with quant's own AR
  (day_ars, market model vs ^SPXEW); export_app --case-only; quant's inbox note
  (expected_abs_car = None) handled: no model verdict shown before M12
Blocked: nothing. S-/S+ stay "not estimable" (user decision 2026-12-08: no full GDELT tone
  before the defense, tone = future work; MR3 dropped)
Needs from others: user, deploy the app on Streamlit Community Cloud by hand (docs/deploy.md)
  and send the URL for the README "Live app" line (M13)
Next: full export_app only after quant's rebuilt events are merged and the scores follow them
  (the store has 1832 events vs 1768 in app/data, scores unchanged: not exported yet); look at
  #102 if planning asks. M12 (final test evaluation) only with the user's written go
