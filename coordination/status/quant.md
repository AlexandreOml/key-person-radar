# Status: quant
Updated: 2026-11-29
Current: unrelated_people placebo cut to train + validation and run on data's celebrity panel (branch quant/placebo-unrelated), PR open; Q10-Q12 for missing S (PR #65) also open
Done: Q1-Q13, company id alignment, weekend UTC shocks (#45), FF3 variant (#47), first real run (#50), threshold scan (#51), placebo / robustness on the news-confirmed sample (#52), QR1 attention-only main sample with real events, Q7, Q8, Q9 (#61), all merged
Blocked: QR2 (sign fallback from finbert_net) waits for MR2 (real headlines_tone); QR3 (news-confirmed sample as robustness, news and tone in the panel) waits for DR1 (GDELT 2017-2025); QR4 (Q10-Q12) waits for MR1 (real scores)
Needs from others: data: GDELT 2017-2025 (DR1) and the panel rebuilt with the 0.1 std floor (#62); ml: headlines_tone (MR2) and real scores (MR1)
Next: QR2, QR3, QR4 as their inputs land; docs/final/02 in week 4 with both funnels
