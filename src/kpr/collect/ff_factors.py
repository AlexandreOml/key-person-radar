"""Download Fama-French daily 3 factors (US and Developed Europe) into the ff_factors table.

Owner: data session. Task D14 in PARALLEL_SESSIONS.md §7. Dossier §7.5, §11.4.
Source: Kenneth French data library, "Fama/French 3 Factors [Daily]" and
"Fama/French Developed Europe 3 Factors [Daily]" (free zip/CSV, no key). The CSVs are in
percent: divide by 100 (kpr.build.returns.read_ff3_csv already does this).
"""

from __future__ import annotations


def main(argv: list[str] | None = None) -> int:
    raise NotImplementedError("kpr.collect.ff_factors: data session, task D14")


if __name__ == "__main__":
    raise SystemExit(main())
