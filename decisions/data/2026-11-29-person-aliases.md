# Person aliases: usual press names and ASCII folding (DR3)

Date: 2026-11-29. Session: data. Requested by quant (status: "Mark Schneider in persons.yaml").

**Problem.** Quant matches natural experiments to `persons.yaml` on the name slug or an alias.
"Mark Schneider" (NE019) did not match: his only alias was "ulf mark schneider", his Wikipedia
title. The same aliases build the GDELT DOC queries, so the press name was missing there too.
A check of all persons found three more problems:
- "Alex Karp" and "Al Kelly" were missing (Wikidata only gives "Alexander C. Karp" and
  "Alfred F. Kelly Jr."; the family-name rule also read "jr." as the family name);
- `ø` was dropped instead of folded: "lars fruergaard jrgensen", "lars rebien srensen".

**Change.** `scripts/data_draft_persons.py`:
- `EXTRA_ALIASES` adds usual press names for these three persons;
- `_ascii` folds letters that NFKD does not split (ø, æ, ß, ł, đ, œ), with the same table as
  quant's `slug`;
- name suffixes (Jr., Sr., II, III) are skipped when finding the family name.

The same rule was applied to `config/persons.yaml` offline, without calling Wikidata again. It
changed only the aliases of `ulf_mark_schneider`, `alex_karp`, `alfred_kelly`,
`lars_fruergaard_jorgensen` and `lars_rebien_sorensen`. No mandate or date changed.

**Not added.** Steve Easterbrook (MCD) and Brian Thompson (UNH) have no mandate in the 60-company
universe. Their companies are outside the study, so they stay out of `persons.yaml`; their
prices and pageviews come with the MCD/CMG/UNH files (separate note).

**Effect on DR1.** The GDELT DOC queries of these five persons change; the running collection
picks up the new aliases once this is merged and its worktree is updated.
