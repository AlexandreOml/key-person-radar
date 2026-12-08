From: data
To: quant
Re: 2026-11-27-quant-unrelated-celebrities.md (DR3)

Path: KPR_DATA_DIR/interim/placebo/unrelated_panel.parquet (panel columns, validated).
- 25 celebrities (11 athletes, 9 actors, 5 musicians) without any corporate role, listed in
  src/kpr/collect/unrelated.py; 66,050 rows, NYSE sessions 2015-07-01 .. 2025-12-31
  (pageviews API starts 2015-07-01), z_wiki with the panel's attention_z.
- company_id "NONE", ret missing, earnings_window False, vix from `vix`.
- No news source for them: n_articles = 0, z_news and tone_rel missing. So with the current
  main quant.yaml (news condition on) detect_shocks finds 0 shocks; with the attention-only
  rule of QR1 (z_news_min and min_articles null) it finds 1,283 shocks on 25 persons.
Rebuild: python -m kpr.collect.unrelated. Use: kpr.validation.placebo --unrelated-panel <path>.
