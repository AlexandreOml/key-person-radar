Date: 2026-11-28
Session: data
Decision: manual check of the mandates in config/persons.yaml (asked by the user on 2026-11-28)
- Scope: the 92 mandates of coordination/inbox/user/2026-11-27-data-persons-check.md (draft
  dates that differed from Wikidata or were absent from it), plus one mandate added.
- Method: for each mandate, the dated sentences of the person's English Wikipedia page (read
  on 2026-11-28, so pages already show 2026 events), and for US companies the nearest SEC
  8-K item 5.02 filing (officer change) within 60 days before or 10 days after the date, from
  raw/edgar/officer_changes.csv. Each mandate gets `source_check: manual-claude (<confidence>)`
  and a `source` field listing the URLs. Company press releases of European firms were not
  fetched one by one: for them Wikipedia is the only source.
- Corrections:
  - Tim Cook (AAPL): CEO until 2026-08-31, executive chair from September 2026.
  - Bob Iger (DIS): second CEO stint ends 2026-03-17; Josh D'Amaro CEO from 2026-03-18.
  - Christophe de Margerie (TTE): CEO from 2007-02-14 (the draft had 2010).
  - Laurent Freixe / Philipp Navratil (NESN): handover on 2025-09-01.
  - Murray Auchincloss (BP): dismissed in December 2025, end set to 2025-12-17; Carol Howle
    added as interim CEO 2025-12-18 .. 2026-03-31 (dates from Wikidata, low confidence).
  - Brian Chesky (ABNB): CEO title from fall 2010 (day approximate; before the period).
  - Jensen Huang (NVDA): brief resignation and reinstatement in 2026 noted (Wikidata end
    2026-11-12); his mandate stays open. Relevant for the Nvidia 2026 case study (Q12).
- Confirmed as drafted (Wikidata had only a year or a wrong date): Disney (Iger 2005-10-01 ..
  2020-02-24, Chapek 2020-02-25 .. 2022-11-19), Coca-Cola (Kent until 2017-04-30, Quincey
  from 2017-05-01), PepsiCo (Nooyi 2006-10-01 .. 2018-10-02), Strategy (Saylor CEO until
  2022-08-07, executive chair from 2022-08-08), Visa (Kelly CEO from 2016-12-01), Schultz's
  two Starbucks stints, Larry Page as CEO of the listed company (Google then Alphabet)
  2011-04-04 .. 2019-12-02.
- Confidence: 84 high, 4 medium (no Wikipedia page, SEC filing only: GameStop and Intel
  interim CEOs), 5 low (no primary source found: Phong Le, Fernando Fernández, Olivier Blum,
  Murray Auchincloss's end date, Carol Howle). These five are the first to spot-check.
Why: dossier §4.4 step 5 and §5.6; dates drive succession resets and natural experiments.
