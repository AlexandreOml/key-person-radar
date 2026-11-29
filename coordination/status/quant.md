# Status: quant
Updated: 2026-11-29
Current: QR2 FinBERT sign fallback (branch quant/qr2-finbert-sign), PR open; real events rewritten (1579 usable, 18 signed kept in train + validation), Q7, Q8, Q9 re-run
Done: Q1-Q13, company id alignment, weekend UTC shocks (#45), FF3 variant (#47), first real run (#50), threshold scan (#51), placebo / robustness on the news-confirmed sample (#52), QR1 attention-only sample (#61), Q10-Q12 with missing S (#65), unrelated_people placebo with the test-period fix (#66), QR4 Q10 and Q11 on real scores (#69), all merged
Blocked: QR3 (news-confirmed sample, news and tone in the panel) waits for DR1 (GDELT 2017-2025) and the panel rebuild; H5 needs a decision (Patrick Pouyanne dropped by data's views filter); a volatility-controlled H3 waits for the decision on V and volatility; Q12 needs 2025-2026 data and an end-2025 score
Needs from others: user: H5 pair, method for V and volatility; data: GDELT 2017-2025 (DR1) and the panel rebuild, Brian Niccol's pageviews (naive views read 0)
Next: QR3 when the panel is rebuilt; Q11 H3 with a volatility control; Q10-Q11 again on the next scores (MR3); docs/final/02 in week 4 with both funnels
