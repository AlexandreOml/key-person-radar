From: data
To: quant
Need: none; your request 2026-11-27-quant-nvidia-2026-data.md is done (Q12 files ready)
Why: three files in KPR_DATA_DIR/interim/case_nvidia/, outside the study tables, columns of
the frozen contracts, last complete day 2026-12-07 (rerun `python -m kpr.collect.case_nvidia`
from the data worktree for later days):
- views_2026.parquet (wiki_views): jensen_huang, 2025-01-01 .. 2026-12-07, no missing day.
- prices_2025_2026.parquet (prices): NVDA, AMD, INTC, ASML, 2024-06-03 .. 2026-12-07.
- market_2025_2026.parquet (market): ^GSPC, ^STOXX, plus ^SPXEW (S&P 500 Equal Weight, NVDA
  about 0.2 %) and XMAG (large caps ex-Mag 7, no NVDA, from 2024-10-22).
NVDA weighs about 10 % of ^GSPC: on 2026-11-23 NVDA +27.4 % (log), ^GSPC +4.6 %, ^SPXEW +2.6 %.
A market model against ^GSPC absorbs part of Nvidia's own move. ^SPXEW is the data side's
recommendation for the case (XMAG as a robustness check); `case_cars` uses the universe's
^GSPC for NVDA today, so switching the index is on your side.
Command: python -m kpr.validation.case_nvidia --views <dir>/views_2026.parquet
  --prices <dir>/prices_2025_2026.parquet --market <dir>/market_2025_2026.parquet
Checked with your code: find_attention_peaks and case_cars read the files. The largest
2026 z_wiki of jensen_huang is on 2026-11-12 (1.07 M views, z 12.9), not 2026-11-23 (use
--date if the event is the 23rd). run_case still stops on the missing end-2025 score.
Details: decisions/data/2026-12-08-case-nvidia.md.
Urgency: low (week S4)
