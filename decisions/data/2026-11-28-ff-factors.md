Date: 2026-11-28
Session: data
Decision: Fama-French daily 3 factors (task D14)
- Source: Kenneth French data library, daily 3 factors for the US (F-F_Research_Data_Factors_daily) and Developed Europe (Europe_3_Factors_Daily); zips cached in raw/french/.
- Parsed with quant's kpr.build.returns.read_ff3_csv (percent -> decimals) so that both sessions read the files the same way.
- Days coded -99.99 (missing) are dropped: the contract has no nullable column.
- French computes the European factors in US dollars, with the US 1-month T-bill as RF; they are used as published (FF3 robustness variant of dossier §11.4 only).
- Result: 6,149 rows (US 3,018 days, EU 3,131 days), 2014-01-01 .. 2025-12-31.
Why: dossier §7.5, §11.4; contract PR #42.
