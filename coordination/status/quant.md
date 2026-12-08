# Status: quant
Updated: 2026-12-08 21:00
Current: events / placebos rerun on the rebuilt panel (branch quant/events-panel-rebuild, draft PR), PAUSED for low memory (0.8 GB free). Handover steps below
Done: Q1-Q13, company id alignment, weekend UTC shocks (#45), FF3 variant (#47), first real run (#50), threshold scan (#51), placebo / robustness on the news-confirmed sample (#52), QR1 attention-only sample (#61), Q10-Q12 with missing S (#65), unrelated_people placebo with the test-period fix (#66), QR4 on the first real scores (#69), QR2 FinBERT sign fallback (#72), SCAR variant (#76), QR4 benchmark (#78), inbox cleanup (#84), SCAR robustness and random-date placebo fix (#87), Q12 Nvidia 2026 (#95), all merged
State of KPR_DATA_DIR: processed/events/events.parquet (2,271 shocks, 1,634 kept: 957 train, 325 validation, 348 test) and processed/validation/event_study_default.txt are on the rebuilt panel (19:46); placebo_events, robustness*, robustness_scar/ and scar_robustness* still read the 2026-11-29 events. Old files saved in the quant session's scratch folder (before_rebuild)
Handover (quant worktree, foreground, one step at a time, no parallel pytest):
  1. python -m kpr.validation.placebo --unrelated-panel C:/dev/kpr-data-store/interim/placebo/unrelated_panel.parquet
  2. python -m kpr.validation.robustness
  3. python -m kpr.validation.robustness --score mean_abs_scar --out-dir C:/dev/kpr-data-store/processed/validation/robustness_scar
  4. python -m kpr.validation.scar_robustness
  5. decision note decisions/quant/2026-12-08-events-panel-rebuild.md (counts before/after: kept 1,579 -> 1,634; +44 Pouyanne, +19 Armstrong; -4 Pinault earnings, -7 no longer shocks; signs unchanged 14 negative / 4 positive in train + validation), status, PR ready for review
  Note: #98 restores Kering earnings in config/earnings_manual.csv but interim/earnings is not rebuilt yet (data's GDELT rebuild); events must be rerun again after that rebuild
Blocked: memory; H2 needs signed events (QR3, panel with tone_rel); Q12 verdict waits for the M12 go
Next: finish the rerun (steps above), H5 on V (moves data-panel-rebuild note to done; Brian Niccol naive score NaN is kept), then QR3 and H2-H5, Q10-Q12 on the tone panel
