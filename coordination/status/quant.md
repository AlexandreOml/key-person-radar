# Status: quant
Updated: 2026-12-08 22:00
Current: events / placebos / Q9 / SCAR robustness rerun on the rebuilt panel done (branch quant/events-panel-rebuild, PR #101). SCAR headline weakens: 0.85 vs 0.74 (random dates, [0,2]), gap 0.11, CI [0.03, 0.20], two-sided p = 0.03 (decisions/quant/2026-12-08-events-panel-rebuild.md)
Done: Q1-Q13, company id alignment, weekend UTC shocks (#45), FF3 variant (#47), first real run (#50), threshold scan (#51), placebo / robustness on the news-confirmed sample (#52), QR1 attention-only sample (#61), Q10-Q12 with missing S (#65), unrelated_people placebo with the test-period fix (#66), QR4 on the first real scores (#69), QR2 FinBERT sign fallback (#72), SCAR variant (#76), QR4 benchmark (#78), inbox cleanup (#84), SCAR robustness and random-date placebo fix (#87), Q12 Nvidia 2026 (#95), all merged
Blocked: H2 needs signed events (QR3, panel with tone_rel); Q12 verdict waits for the M12 go
Needs from others: ml: scores on the rewritten events (for H5) and the new SCAR headline for the app; data: earnings table rebuild (#98); user: M12 go
Next: H5 on V (needs ml scores on the new events; moves the data-panel-rebuild note to done; Brian Niccol naive score NaN kept), rerun events after data's earnings rebuild (#98), then QR3 and H2-H5, Q10-Q12 on the tone panel; Q12 into processed/validation
