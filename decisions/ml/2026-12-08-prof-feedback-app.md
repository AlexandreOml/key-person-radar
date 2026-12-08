Date: 2026-12-08
Session: user request (Nhu), app files owned by ml
Decision: the four remarks of the professor on the app, implemented in the app only
- A1, "we see the impact when the CEO spoke, but not the context": a shock sheet
  (app/shock.py), on the Person page (pick a shock, largest attention first) and in the Shock
  explorer (click a row). It shows the price indexed to 100 on J-1 and the Wikipedia views from
  J-10 to J+10, the abnormal return J0..J+2, the abnormal return J-5..J-1 (anticipation), the
  raw move split into the market-explained part and the abnormal part, the size of the move
  against the stock's usual 3-day abnormal move (std of daily abnormal returns over 60 sessions
  ending 10 sessions before J0, times sqrt(3)), and the views against their median. All from
  app/data/daily.parquet; nothing new is exported. Earnings within one session are already out
  of the sample, which the sheet says.
- A2, "we have the date but not what was said": the sheet lists up to 3 headlines of J-1 and J0
  from an optional app/data/headlines.parquet. The export does not write it yet (request in
  coordination/inbox/ml/2026-12-08-user-headlines-export.md); until then the sheet says no
  headline is available.
- A3, "show the company, even the logo, when comparing two people": pickers read
  "Jensen Huang — Nvidia (NVDA)", the chart axis shows the person and the company, and each
  side gets a company card (id badge or logo, sector, region, role, founder). Logos are
  optional files in app/assets/logos/<company_id>.png (none committed yet; trademark line shown
  when one is used).
- A4, "simpler to use": a search box on Home ("Huang" or "Nvidia" opens the person's page), a
  plain-English sentence at the top of the Person page (mean absolute abnormal move on shocks
  against an ordinary 3-day stretch, worded as an association), a "How to read the numbers"
  box, S- / S+ cards and the tone chart hidden while no tone exists, returns in % in tables.
- Not done: merging the 8 pages into 4. tests/ml/test_app.py checks that every page of the
  dossier (§12.2) exists, and the defense is on Friday; the search box covers the main need.
Why: professor's feedback of 2026-12-08; dossier §12.2 and §12.4 (honest display: association
wording, no ranking, intervals kept).
