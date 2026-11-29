# Views-filter exemption: Patrick Pouyanné

Date: 2026-11-29. Session: data. User decision of 2026-11-29 ("Oui, applique-les"), relayed
by the planning session.

**Decision.** `config/params/data.yaml` gets an explicit list
`selection.views_filter_exempt: [patrick_pouyanne]`. Persons on this list stay in the panel
even when their median daily views are under `min_median_daily_views` (200).
- Why: Patrick Pouyanné (TotalEnergies CEO) is the counterpoint to Jensen Huang in
  hypothesis H5 (Nvidia vs TotalEnergies). His median is 191 views/day over his mandate, just
  under the threshold, which would drop him.
- No other person is exempted; any addition needs a request from the user.

**Code.**
- `kpr.build.panel.select_persons(..., views_exempt=...)`: an exempt person is selected
  despite the views filter, and `selection.csv` gives the reason ("exempt from the views
  filter (median views 191)"). The Trends filter, currently off, would still apply.
- `kpr.collect.gdelt.needed_persons` uses the same list, so the GDELT DOC collection (DR1)
  now targets 68 persons instead of 67, Pouyanné included. His Wikipedia views were already
  collected (`wiki_views` covers every person of `persons.yaml`).
