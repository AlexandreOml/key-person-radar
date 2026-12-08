Date: 2026-12-08
Session: data
Decision: data of the Nvidia 2026 case study (quant Q12, dossier §11.6), and a market index
in which Nvidia weighs little or nothing
- Files in KPR_DATA_DIR/interim/case_nvidia/, outside the study tables, with the columns of
  the frozen contracts (`kpr.collect.case_nvidia`, raw cache raw/case_nvidia/):
  - views_2026.parquet (wiki_views): jensen_huang, 2025-01-01 .. 2026-12-07, 706 days, none
    missing; English page plus its former title "Jen-Hsun_Huang", as in kpr.collect.wiki.
  - prices_2025_2026.parquet (prices): NVDA, AMD, INTC, ASML, 2024-06-03 .. 2026-12-07,
    2,537 rows; same method as kpr.collect.prices.
  - market_2025_2026.parquet (market): ^GSPC, ^STOXX, ^SPXEW, XMAG, same dates, 2,427 rows.
- Last day = the last complete one (2026-12-07 on a run of 2026-12-08): the bar of the day
  of the run is intraday while the US market is open.
- Check: on 2025, the overlap with the study tables is identical (returns within 5e-7,
  views equal), so the case and the study use the same data.
- Index excluding Nvidia. NVDA weighs about 10 % of the S&P 500 (and of the QQQ), so on its
  own shock it moves the market index of the market model: on 2026-11-23, NVDA +27.4 % (log
  return), ^GSPC +4.6 %, S&P 500 Equal Weight +2.6 %. 10 % of NVDA's move is about 2.7 points
  of the S&P 500's, so an abnormal return against ^GSPC removes part of Nvidia's own
  reaction (beta x market return).
  - **^SPXEW (S&P 500 Equal Weight index), recommended.** It exists on yfinance, with the
    whole period (from 2024-06-03). Each stock weighs 1/503 at every quarterly rebalancing,
    so NVDA weighs about 0.2 %. It is a price index, like ^GSPC. Correlation with NVDA
    2024-2026: 0.41 (^GSPC: 0.71), so the market model's beta will be lower, which is
    expected.
  - XMAG (Defiance Large Cap ex-Mag 7 ETF), robustness: excludes NVDA and the six other
    largest US stocks entirely, but it starts on 2024-10-22 (enough for 250 sessions before
    2026-11-23) and it is an ETF: its close drops on distribution days (a few, small).
  - Not available on yfinance: the S&P 500 ex-Information Technology index (no quote) and
    the S&P 500 IT sector index (^SP500-45: one day of history only). Rebuilding the
    S&P 500 without NVDA from its weight would need the daily total market value of the
    index, which yfinance does not give.
- Choosing the index of the case is quant's call (kpr.validation.case_nvidia uses the
  universe's ^GSPC for NVDA today): both are in the market file, under their own index_id.
Why: dossier §11.6 (Nvidia 2026 case, net-of-market CAR), §7.5 (market model).
Alternatives considered: adding 2026 rows to the study tables (rejected: events.py refuses
dates after 2025, and no 2026 row must reach the events or the models); the Nasdaq-100 Equal
Weight (^NDXE, also on yfinance; rejected as the main choice: NVDA is a Nasdaq stock but the
universe's benchmark for US companies is the S&P 500).
