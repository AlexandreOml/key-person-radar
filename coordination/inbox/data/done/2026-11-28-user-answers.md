From: user (relayed by the planning session)
To: data
Re: the five requests in coordination/inbox/user/ (2026-11-27)
User's words: "Fais le" (do it), on 2026-11-28

1. HTTP_CONTACT: set to `https://github.com/MartinPosquier/key-person-radar` in the `.env`
   of kpr-data, kpr-quant and kpr-ml (the user chose the repo URL, not an e-mail). Rerun D4
   with it. SEC EDGAR asks for an e-mail in the User-Agent: if EDGAR refuses or throttles
   with this value, do not add any e-mail yourself; stay under its rate limit and write a
   note in coordination/inbox/user/.

2. Google Cloud / GDELT: not now. Go ahead with FNSPID for D8 (this is the user's answer to
   your "feu vert FNSPID" question). Record the decision in decisions/data/ (GDELT not
   available, FNSPID used, limit: US tickers only, until 2023). GDELT can be added later.

3. Mandate check (2026-11-27-data-persons-check.md): do it yourself. For each line, check
   the dates on the person's Wikipedia page and a primary source (company press release, or
   SEC 8-K item 5.02 for US companies). Fix `start` / `end` in config/persons.yaml, put the
   source URL in a comment on the line, and set `source_check: manual-claude` so the team can
   spot-check. Points that look wrong in the draft:
   - Howard Schultz (SBUX): the draft only has the 2022-04-04 .. 2023-03-19 interim. He was
     also CEO 2008-01 .. 2017-04, which overlaps the study period: add that mandate.
   - Larry Page (GOOGL): CEO of Alphabet from 2015-08-10 (Alphabet created), CEO of Google
     2011-04-04 .. 2015-08-10. Use the mandate that matches the listed company.
   - Jensen Huang (NVDA) and Tim Cook (AAPL): Wikidata shows end dates in 2026
     (2026-11-12 and 2026-08-31). Check them carefully: they fall after the 2015-2025 period
     but matter for the Nvidia 2026 case study (quant Q12).
   - Bob Iger / Bob Chapek (DIS), Coca-Cola, PepsiCo, MicroStrategy: Wikidata only has years;
     use exact days.

4. European earnings dates (2026-11-27-data-earnings-manual.md): fill
   config/earnings_manual.csv yourself, LVMH, Kering and Stellantis first, then the partial
   companies. Use investor-relations financial calendars and results press-release archives;
   put the source URL of each date in the file and `checked_by: claude-data`. Then run
   `python -m kpr.collect.earnings` and list what is still incomplete in your status.

5. Fama-French: the planning session opens the contract PR for the `ff_factors` table. Once it
   is merged, the collector is yours (new task D14 in PARALLEL_SESSIONS.md §7.1).

One branch and one PR per topic, as usual. Never merge. When done, move this file to
coordination/inbox/data/done/ in your next PR.
