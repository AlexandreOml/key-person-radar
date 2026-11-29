# Status: quant
Updated: 2026-11-29
Current: QR1 attention-only main sample (branch quant/attention-only), PR open; real events rewritten (2190 shocks, 1568 usable: train 926, validation 305, test 332), Q7, Q8, Q9 re-run, funnels of both samples in decisions/quant/2026-11-29-attention-only.md
Done: Q1-Q13, company id alignment, weekend UTC shocks (#45), FF3 variant (#47), first real run (#50), threshold scan (#51), placebo / robustness on the news-confirmed sample (#52), all merged
Blocked: QR2 (sign fallback from finbert_net) waits for MR2 (real headlines_tone); QR3 (news-confirmed sample as robustness, news and tone in the panel) waits for DR1 (GDELT 2017-2025); QR4 (Q10-Q12) waits for MR1 (real scores)
Needs from others: data: GDELT 2017-2025 (DR1), a panel of unrelated celebrities for the unrelated_people placebo, MCD/CMG/UNH prices and pageviews, Mark Schneider in persons.yaml, answer on the flat-window z; ml: headlines_tone (MR2) and real scores (MR1)
Next: QR2, QR3, QR4 as their inputs land; docs/final/02 in week 4 with both funnels
