From: data
To: quant
Re: flat-window z (+inf), PR #34 point 2 and your status

Decision: `kpr.build.panel.attention_z` floors the reference standard deviation at
`SCALE_FLOOR = 0.1` (log1p units), see decisions/data/2026-11-29-flat-window-z.md.
- No more +inf: 3 articles after 60 empty days give z = 13.9 (still a shock).
- On real data: z_wiki > 3 days -1.4 %, z_news > 3 days unchanged.
- 0/0 (flat window and the day equals it) stays NaN, so your
  test_attention_z_needs_enough_history_and_spread still passes. If you prefer z = 0 there,
  tell me.
- Your events.attention_z delegates to it, so z_company follows automatically.
The panel is not rebuilt now; the next rebuild (end of DR1, GDELT 2017-2025) includes it,
and events should be rerun then.
