# Leader grid: the seven questions and the game rules

Date: 2026-12-08. Session: ml. Requested by the user (Figma frame "Leader grid (light)").
Page: `app/pages/1_Leader_grid.py`, logic in `app/grid.py`.

## Rule

The questions read role, sector, region, attention shocks and stock volatility only. **No
question uses V, its interval, the benchmark gap, Pi or S⁻ / S⁺** (user request). Tiles are in
alphabetical order of surname (`app/names.py`), never sorted by a score. The tests check both.

## Definitions (one row per leader, latest year with a score)

| Question | Yes when | Count of yes (current `app/data`, 62 leaders) |
| --- | --- | --- |
| Founder of the company? | `founder` in `entities` (from `mandates`) | 19 |
| Software company? | sector = "Software" | 12 |
| CEO or chair? | role is "CEO" or "chair" ("other": Larry Page, Sergey Brin) | 60 |
| European company? | region = "EU" | 16 |
| Tech sector? | sector in Software, Semiconductors, Interactive Media, Technology Hardware, Internet Retail | 24 |
| At least 10 attention shocks? | kept shocks (not excluded) visible in the app, test years hidden | 52 |
| Stock more volatile than the median? | `vol_ann` of the latest year above the median of the 62 leaders | 31 |

Update 2026-12-09 (final export on quant's last events, with Brian Armstrong and Patrick Pouyanné):
64 leaders; yes counts founder 20, software 12, CEO or chair 62, Europe 17, tech 24, at least 10
shocks 54, more volatile than the median 32.

Choices that the request did not settle:

- **Tech sector.** The universe has no "tech" flag, so the list of sectors above is the choice.
  Entertainment (Netflix, Spotify, Disney) and Capital Markets (Robinhood) are not counted;
  Internet Retail (Amazon) is.
- **CEO or chair.** The user asked "CEO ou président"; the mockup reads "CEO (not chair)?". The
  user's wording is used. It is a weak question (60 of 62), kept as asked.
- **Shocks** are counted on what the app shows (train and validation; test years closed until
  M12), so the answer never reveals anything about the test period.
- **Volatility**: a missing `vol_ann` would answer "No" (none is missing today).

## Game

- "New game" draws one leader uniformly at random (`random.Random()`); the draw stays in the
  server-side session state and is never shown before it is found.
- Each "Ask" answers one question about the mystery leader and dims the tiles that disagree.
- "Make a guess" offers the leaders still possible. A wrong guess dims that tile and **counts as
  a question**. A right guess ends the game ("Found it: … after N questions").
- Outside a game, the same questions are filters the visitor answers.
