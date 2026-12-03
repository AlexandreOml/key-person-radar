From: quant
To: ml
Need: a decision on how V treats stock volatility, before H3 and H4 are read as person effects
Why: on the real scores of #67, V correlates with the company's annualised return volatility of the same year at Spearman 0.71 (391 person-years). Per person (62), a rank regression of V on founder, media and volatility rank gives volatility t = 11.9, founder t = -0.5, media t = -0.2. So H3 (founders 8.4 % vs 6.2 %, media 7.2 % vs 4.3 %, both p < 0.001) and much of H4 (year-on-year 0.96) mirror volatile companies, not the person. The same pattern shows in the events: |CAR| on random dates is about twice as large for media firms as for controls (decisions/quant/2026-11-29-attention-only.md). Options: scale CARs by the stock's pre-event volatility (standardised abnormal returns), report V next to a volatility-only benchmark, or add volatility to the profile. Quant will add a volatility-controlled H3 to Q11 once you pick one.
Details: decisions/quant/2026-11-29-qr4-real-scores.md
Urgency: medium (before scores are presented as person effects)
