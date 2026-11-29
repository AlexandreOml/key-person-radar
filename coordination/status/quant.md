# Status: quant
Updated: 2026-11-29
Current: QR4 Q10 and Q11 on the first real scores (branch quant/qr4-real-scores), PR open; Q12 not runnable yet (no 2025-2026 data, scores stop at 2023)
Done: Q1-Q13, company id alignment, weekend UTC shocks (#45), FF3 variant (#47), first real run (#50), threshold scan (#51), placebo / robustness on the news-confirmed sample (#52), QR1 attention-only sample (#61), Q10-Q12 with missing S (#65), unrelated_people placebo with the test-period fix (#66), all merged
Blocked: QR2 (sign fallback from finbert_net) waits for MR2 (real headlines_tone); QR3 (news-confirmed sample, news and tone in the panel) waits for DR1 (GDELT 2017-2025) and the panel rebuild; H5 needs a decision (Patrick Pouyanne dropped by data's views filter); a volatility-controlled H3 waits for ml's answer on V and volatility
Needs from others: user: H5 pair (exempt Pouyanne from the views filter or pick another pair); ml: how V treats volatility (inbox note 2026-11-29-quant-v-tracks-volatility.md), headlines_tone (MR2); data: GDELT 2017-2025 (DR1) and the panel rebuilt with the 0.1 std floor (#62), Brian Niccol's pageviews (naive views read 0)
Next: QR2, QR3 as their inputs land; Q11 H3 with a volatility control; Q12 once 2025-2026 data and an end-2025 score exist; docs/final/02 in week 4 with both funnels
