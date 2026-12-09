"""Owner: ml session. Task M14: writes docs/final/numbers/ml.json.

Thin wrapper around kpr.scores.final_numbers (tested in tests/ml/). Run it on the real tables
(KPR_DATA_DIR set); training and validation years only, nothing from the test split.
"""

from kpr.scores.final_numbers import main

if __name__ == "__main__":
    raise SystemExit(main())
